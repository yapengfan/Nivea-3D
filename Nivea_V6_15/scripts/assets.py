"""Preserve the exact source bytes and keep the packed archive relocatable."""
import bpy, hashlib, json, re
from pathlib import Path

def package(root):
    folder=root/'textures'
    folder.mkdir(exist_ok=True)
    entries=[]
    seen=set()
    for im in bpy.data.images:
        if not im.packed_file:continue
        assert len(im.packed_files)==1 and im.source=='FILE',im.name
        data=im.packed_file.data
        suffix='.png' if data.startswith(b'\x89PNG') else '.jpg'
        if suffix=='.jpg':assert data.startswith(b'\xff\xd8'),im.name
        name=im.filepath.replace('\\','/').rsplit('/',1)[-1]
        if not name:
            name=re.sub('[^a-zA-Z0-9]+','_',im.name.split(' •')[0]).strip('_')+suffix
        assert name.lower().endswith(suffix) and name.lower() not in seen,name
        seen.add(name.lower())
        dst=folder/name
        if dst.exists():
            if dst.read_bytes()!=data:raise FileExistsError(dst)
        else:dst.write_bytes(data)
        im.filepath_raw='//textures/'+name
        im.packed_files[0].filepath=im.filepath_raw
        entries.append(dict(image=im.name,path=im.filepath_raw,pixels=list(im.size),color_space=im.colorspace_settings.name,sha256=hashlib.sha256(data).hexdigest()))
    assert len(entries)>=40,len(entries)
    (root/'textures.json').write_text(json.dumps(entries,ensure_ascii=False,indent=2),encoding='utf8')

def verify(root):
    entries=json.loads((root/'textures.json').read_text(encoding='utf8'))
    for e in entries:
        i=bpy.data.images[e['image']]
        assert i.filepath.replace('\\','/')==e['path'] and i.packed_file,i.name
        assert i.colorspace_settings.name==e['color_space'] and list(i.size)==e['pixels']
        data=Path(bpy.path.abspath(i.filepath)).read_bytes()
        assert data==i.packed_file.data and hashlib.sha256(data).hexdigest()==e['sha256'],i.name
    assert not bpy.data.libraries
    assert all(im.packed_file for im in bpy.data.images if im.source=='FILE' and im.users)
    s=bpy.context.scene
    assert len([o for o in s.objects if o.type=='MESH'])==98 and len(s.objects['Dragon Girl | Rig'].data.bones)==199
    assert (1,616,24)==(s.frame_start,s.frame_end,s.render.fps)
    assert s.camera.name=='600 | Showcase'
    assert len([a for a in bpy.data.actions if not a.name.startswith("614 | ")])==18 and len(s.timeline_markers)==6
    assert all(st.action.name.startswith('600 | ') for st in s.objects['Dragon Girl | Rig'].animation_data.nla_tracks[0].strips)
    print('PASS',Path(bpy.data.filepath).name,len(entries),'packed images matched, 98 meshes, 199 bones, 6 new NLA actions plus retained originals and cameras, 616 frames at 24 fps')

if __name__=='__main__':
    verify(Path(bpy.data.filepath).parent)

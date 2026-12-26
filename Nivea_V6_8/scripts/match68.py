from pathlib import Path
import bpy,numpy as np,json,sys
base=Path(__file__).resolve().parent.parent
args=sys.argv[sys.argv.index('--')+1:]
def pixels(path):
    im=bpy.data.images.load(str(path),check_existing=False)
    im.colorspace_settings.name='Non-Color'
    data=np.empty(len(im.pixels),dtype='f')
    im.pixels.foreach_get(data)
    result=np.rint(data.reshape(im.size[1],im.size[0],4)[:,:,:3]*255).astype('i')
    bpy.data.images.remove(im)
    return result
info={}
for name in ['hand','temple','sleeve','frontlock','garter','full']:
    a=pixels(Path(args[0])/'renders'/('B_'+name+'.png'))
    b=pixels(base/'renders'/('Nivea_'+name+'.png'))
    diff=abs(a-b)
    info[name]=dict(mean=float(diff.mean()),maximum=int(diff.max()),pixels=int((diff.max(axis=2)>0).sum()))
    print(name,info[name])
a,b=[json.loads((d/'checks'/'approved.json').read_text('utf8')) for d in [Path(args[1]),base]]
for key in ['actions','bones','strips','maps','markers','playback']:assert a[key]==b[key],key
changed=[n for n,v in b['meshes'].items() if a['meshes'].get(n)!=v]
print('Mesh data changes vs 6.3',changed)
assert not any(n.startswith(('Lid','Head and hair','Mouth','Wing','Tail')) for n in changed)
(base/'checks'/'compare.json').write_text(json.dumps(dict(vs_review_B_8bit=info,changed_mesh_payloads_vs_63=changed),indent=2,ensure_ascii=False),'utf8')

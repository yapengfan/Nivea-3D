import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from atelier import *
from parts615 import SETS,PARTS
ctrl=s.objects[PARTS]
def toggle(v):
 for k in SETS:ctrl[k]=v
 ctrl.update_tag();bpy.context.view_layer.update()
 mat=get(body.evaluated_get(dg).data.polygons,'material_index',1,'i')
 print('wardrobe',v,len(mat),sum(mat==6),flush=True)
 assert bool((mat==6).any())==v
 for n,oo in SETS.items():
    for name in oo:
        o=s.objects[name];assert o.hide_viewport==o.hide_render== (not v),name
toggle(False)
toggle(True)
ctrl['Long flounces']=False;ctrl.update_tag();bpy.context.view_layer.update()
assert s.objects['Blossom | Side hem.R'].hide_render and not s.objects['Blossom | Hem.R'].hide_render
assert len(s.objects['Dress | lower hem motifs.R'].evaluated_get(dg).data.polygons)<len(s.objects['Dress | lower hem motifs.R'].data.polygons)
toggle(False)
assert not any(not f.driver.is_valid for o in s.objects if o.animation_data for f in o.animation_data.drivers if 'hide_' in f.data_path)
print('switches OK',len(SETS))
if len(args):
 sys.argv[sys.argv.index('--')+1:]=[args[0],'light2','front']
 exec((Path(__file__).parent/'render615.py').read_text(encoding='utf8'))

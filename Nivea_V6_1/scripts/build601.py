"""Run from V6.0 with -- path/to/new/edition. Other files should be copied alongside first."""
from pathlib import Path
import bpy,sys,json
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import fix_preview
d=Path(sys.argv[sys.argv.index('--')+1]).resolve()
s=bpy.context.scene
path=d/'Nivea_V6.0.1.blend'
assert s['Nivea Version']=='6.0' and not path.exists()
layout=fix_preview.run()
s['Nivea Version']='6.0.1'
s['601 | RGB layout']=json.dumps(layout,ensure_ascii=False)
bpy.data.texts.new('Nivea · V6.0.1').write("""材质预览修正版
保留 V6.0 角色、动作、贴图、UV 和 Cycles 灯光。
头部跳过无关的胸衣和后裙蒙版。身体按材质槽把 14 个标量蒙版存入 601 | Preview masks 的 RGB。
原属性仍保留。编辑该版本的表面蒙版时使用新颜色属性，各槽 R/G/B 的来源顺序如下。
"""+json.dumps(layout,ensure_ascii=False,indent=2))
s.frame_set(1)
bpy.context.view_layer.update()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=False,copy=True)

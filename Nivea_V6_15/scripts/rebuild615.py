"""Orchestrate the Blender passes in a new private build directory. No network or repository access."""
import sys,argparse,subprocess,os
from pathlib import Path
scripts=Path(__file__).resolve().parent
p=argparse.ArgumentParser()
p.add_argument('--blender',default='blender')
p.add_argument('--input',type=Path,required=True,help='6.10 for rebuilding, or 6.15 with --transfer-only')
p.add_argument('--out',type=Path,required=True,help='Empty working directory')
p.add_argument('--transfer',action='store_true')
p.add_argument('--transfer-only',action='store_true')
p.add_argument('--optix',action='store_true')
x=p.parse_args()
source=x.input.resolve(strict=True);dest=x.out.resolve()
if dest.exists() and any(dest.iterdir()):raise SystemExit('Choose an empty output folder')
dest.mkdir(parents=True,exist_ok=True)
os.environ.update(PYTHONDONTWRITEBYTECODE='1',OPENBLAS_NUM_THREADS='4')
def run(*a):
    print('>',*a,flush=True)
    subprocess.run([str(q) for q in a],cwd=dest,check=True)
def ext(k,*args):run(sys.executable,scripts/(k+'.py'),*args)
def bpy(k,start,*args):
    run(x.blender,'--background','--factory-startup','--disable-autoexec',start,'--python-exit-code','1','-P',scripts/(k+'.py'),'--',*args)
curr=source
if not x.transfer_only:
    pigment=dest/'pigment'
    ext('pigment611',pigment);ext('satin_map612',pigment)
    for num,tool in enumerate(['face611','satin612','silver613','bake614','parts615'],11):
        target=dest/f'Nivea_V6_{num}'/f'Nivea_V6.{num}.blend'
        more=[pigment] if num<=12 else ([dest/'motion'] if num==14 else [])
        bpy(tool,curr,target,*more);curr=target
    bpy('verify615',curr,dest/'native.json',source)
if x.transfer or x.transfer_only:
    tmp=dest/'port'
    bpy('stage615',curr,tmp);bpy('sample615',curr,tmp)
    ext('pack615',tmp);ext('islands615',tmp,'Satin','Jewel','Pearl');ext('coverage615',tmp)
    for group in ['Satin','Pearl','Dragon','Jewel']:
        bpy('bake615',tmp/'stage.blend',tmp,tmp/'raw',group,'0','1',*(['--optix'] if x.optix else []))
    ext('maps615',tmp,curr.parent/'textures')
    ext('weights615',tmp);ext('deform615',tmp);ext('gltf615',tmp,tmp/'Nivea_V6.15.glb')
    images=dest/'renders';images.mkdir(exist_ok=True)
    bpy('readback615',curr,tmp,images);bpy('clips615',curr,tmp)
print('Native file',curr,flush=True)

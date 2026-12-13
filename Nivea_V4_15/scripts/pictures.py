import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
from look import *
views={'backdetail':((-1.,0.,.02),(-.085,-.013,.310),.113,810,688),
 'backside':((-.86,.54,.08),(-.086,-.013,.31),.124,840,744),
 'front':((1,0,0),(.143,-.01222,.361),.161,1216,1094),
 'eye':((1,0,0),(.143,-.01222,.361),.092,1300,646),
 'quarter':((.7986,-.6018,0),(.143,-.01222,.361),.153,890,801),
 'head':((1.,.10,.02),(.092,-.012,.381),.273,990,1100),
 'body':((1,.05,.01),(.01,.002,0),1.095,1080,1624),
 'drape':((.92,.41,.075),(.04,-.004,.162),.596,1000,1124),
 'back':((-1.,.03,.07),(.016,-.012,.21),.58,1036,1212),
 'rear':((-.9,.54,.065),(.0,.012,.003),1.099,984,1480),
 'waist':((1,0,0),(.12,-.013,.064),.34,1050,696),
 'chest':((1,.04,0),(.11,-.012,.208),.287,960,828),
 'hem':((1,-.01,0),(.129,-.02,-.377),.574,1170,607),
 'tail':((-.95,.35,.01),(-.11,.19,-.19),.39,906,1040),
 'wing':((.9,.47,.14),(-.035,.177,.165),.347,1040,870),
 'weave':((-1.,0.,.314),(-.00788,-.01338,.3063),.068,900,800),
 'clasp':((-.89,.33,.32),(-.00788,-.01338,.3063),.094,920,774),
 'temple':((.72,.69,.03),(.145,.046,.379),.105,928,824),
 'armlet':((.60,.78,.05),(.102,.082,.214),.152,790,890),
 'knot':((.87,.48,.02),(.169,.058,.077),.091,890,820)}
def grab(label,trial=False,prefix=''):
    h=scene.objects['Head and hair | connected shell']
    c=scene.objects['Face | Animator']
    scene.frame_set(1)
    h['Blink.L']=h['Blink.R']=float({'shut':1.,'half':.51}.get(label,0.))
    c['A']=float(.67 if label=='speech' else 0.)
    c.update_tag();h.update_tag();scene.frame_set(1)
    d,ctr,w,x,y=views[{'shut':'front','half':'eye','speech':'quarter'}.get(label,label)]
    center=Vector(ctr)
    cam.location=center+Vector(d).normalized()*3.
    cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=w
    render.resolution_x=x;render.resolution_y=y
    render.resolution_percentage=84 if trial else 100
    scene.cycles.samples=8 if trial else (18 if label in ('front','weave','knot','head') else 12)
    dest=Path('work/rose415').resolve() if trial else root/'renders'
    render.filepath=str(dest/(prefix+label+'.png'))
    bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    for label in args[1:]:
        grab(label,args[0]!='final','' if args[0]=='final' else args[0])

"""Nivea V6.0 | Cycles film or a supervised lighting setup for stills. Never saves the open file."""
import bpy,sys,math,argparse
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import stage60
SHOTS={
 'hero': (29,14,4.75,1.251,(.04,-.002,.003),1600,2000),
 'front': (1,0,4.25,1.252,(.025,-.012,.002),1440,1800),
 'back': (86,183,4.4,1.255,(-.06,-.012,.002),1440,1800),
 'profile': (24,90,5.,1.267,(-.052,-.012,.003),1440,1800),
 'bow': (169,-23,8.1,1.228,(.088,-.008,-.025),1440,1800),
 'heart': (265,-9,3.2,.762,(.106,-.012,.169),1440,1800),
 'welcome': (370,-5,6.,1.56,(.03,-.027,-.018),2100,1660),
 'turn': (465,9,3.4,.543,(.128,-.013,.244),1440,1620),
 'joy': (580,12,4.25,1.266,(.022,-.028,.002),1440,1800),
 'wing': (87,162,6.6,.747,(-.095,-.003,.163),1664,1472),
 'train': (563,14,7.7,.64,(.082,-.011,-.313),1380,1380),
 'gaze': (424,3,1.2,.233,(.116,-.012,.361),1400,1400)
}
p=argparse.ArgumentParser()
p.add_argument('folder',type=Path)
p.add_argument('--shots',nargs='+')
p.add_argument('--samples',type=int,default=6)
p.add_argument('--width',type=int,default=864)
p.add_argument('--start',type=int,default=1);p.add_argument('--end',type=int,default=616)
p.add_argument('--scale',type=float,default=1.)
p.add_argument('--test',nargs='+',type=int)
args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
dst=args.folder.resolve();dst.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene;r=s.render
stage60.quality(s,args.samples);r.resolution_percentage=100
r.use_overwrite=False
if args.shots:
    cam=s.camera;gallery=s.objects[stage60.ROOT]
    for owner in [cam,cam.data,gallery]:owner.animation_data_clear()
    for k in args.shots:
        fn=dst/(k+'.png')
        if fn.is_file():continue
        i,y,pitch,h,pos,w,v=SHOTS[k]
        s.frame_set(i);stage60.pose(gallery,cam,y,pitch,h,pos)
        r.resolution_x=round(w*args.scale);r.resolution_y=round(v*args.scale)
        r.filepath=str(fn);bpy.ops.render.render(write_still=True)
else:
    r.resolution_x=args.width;r.resolution_y=round(args.width*1.25)
    if args.test:
        for i in args.test:
            s.frame_set(i);r.filepath=str(dst/('frame_%04d.png'%i));bpy.ops.render.render(write_still=True)
    else:
        r.filepath=str(dst/'nivea_####')
        s.frame_start=args.start;s.frame_end=args.end;s.frame_step=1
        s.frame_set(args.start)
        bpy.ops.render.render(animation=True)

"""Live viewport benchmark. Launch Blender UI in a separate session with this script.
  blender --disable-autoexec -M character.blend -P view.py -- six [reports-dir]
Does not save the blend. The test process quits at the end.
"""
import bpy,gpu,time,statistics,traceback,sys,json
from pathlib import Path
s=bpy.context.scene
args=sys.argv[sys.argv.index('--')+1:]
testmode=args[0]
dest=Path(args[1]).resolve() if len(args)>1 else Path(__file__).resolve().parent
dest.mkdir(parents=True,exist_ok=True)
bpy.context.preferences.use_preferences_save=False
win=bpy.context.window_manager.windows[0]
a=next(a for a in win.screen.areas if a.type=='VIEW_3D')
sp=a.spaces.active
r=next(r for r in a.regions if r.type=='WINDOW')
def log(*args): print("P",round(time.time(),3),*args,flush=True)
log("BACKEND",gpu.platform.backend_type_get(),gpu.platform.renderer_get(),s.sync_mode,s.render.fps,sp.shading.type,sp.shading.use_scene_lights,sp.shading.use_scene_world,sp.overlay.show_overlays)
state=0
draws=[]
t0=time.perf_counter()
m=0
assert testmode in ('six','full','captures')
jobs=[('breath',1,{}),('bow',145,{}),('heart',240,{}),('welcome',339,{}),('turn',445,{}),('sway',551,{})]
if testmode=='full':jobs=[('timeline',1,{})]
if testmode=='captures':jobs=[('front',1,{}),('back',86,{}),('heart',265,{}),('turn',465,{})]
report={'version':bpy.app.version_string,'model':Path(bpy.data.filepath).name,'device':gpu.platform.renderer_get(),'backend':gpu.platform.backend_type_get(),'results':[]}
def post():
    if bpy.context.area!=a:return
    if state==1 and (not draws or s.frame_current!=draws[-1][0]):draws.append((s.frame_current,time.perf_counter()))
handler=bpy.types.SpaceView3D.draw_handler_add(post,(), 'WINDOW','POST_PIXEL')
def test():
    global state,m,t0
    try:
        with bpy.context.temp_override(window=win,area=a,region=r):
            label,start,cfg=jobs[m]
            if state==0:
                assert sp.shading.type=='MATERIAL'
                s.sync_mode='NONE'
                s.frame_set(start)
                state=4 if testmode=='captures' else 3
                a.tag_redraw()
                return 2.25 if testmode=='captures' else 1.15
            if state==3:
                draws.clear()
                log('start',label,sp.shading.type,sp.shading.use_scene_lights,sp.shading.use_scene_world,r.width,r.height)
                t0=time.perf_counter()
                state=1
                bpy.ops.screen.animation_play(sync=False)
                return .1
            if state==1:
                if testmode=='full':
                    if not any(k==s.frame_end for k,t in draws) and time.perf_counter()-t0<105:return .018
                elif len(draws)<42 and time.perf_counter()-t0<13:return .025
                state=2
                if win.screen.is_animation_playing:bpy.ops.screen.animation_cancel(restore_frame=False)
                use=draws[2:] if len(draws)>5 else draws
                if testmode=='full':
                    use=draws[:next(i+1 for i,(k,v) in enumerate(draws) if k==s.frame_end)]
                if len(use)>1:
                    deltas=[y[1]-x[1] for x,y in zip(use,use[1:])]
                    item=dict(label=label,mode=sp.shading.type,region=[r.width,r.height],start=use[0][0],end=use[-1][0],count=len(use),fps=round(1/statistics.mean(deltas),2),median_ms=round(statistics.median(deltas)*1000,1),max_ms=round(max(deltas)*1000,1),ms=[round(1000*d,2) for d in deltas])
                    log('result',label,item['start'],item['end'],'fps',item['fps'],'med_ms',item['median_ms'],'max_ms',item['max_ms'])
                    item['continuous']=all(v[0]+1==w[0] for v,w in zip(use,use[1:]))
                    report['results'].append(item)
                    (dest/(testmode+'.json')).write_text(json.dumps(report,ensure_ascii=False,indent=1),encoding='utf8')

            if state==4:
                bpy.ops.screen.screenshot_area(filepath=str(dest/(label+'.png')))
            m+=1
            if m==len(jobs):
                bpy.types.SpaceView3D.draw_handler_remove(handler,'WINDOW')
                log('DONE')
                bpy.ops.wm.quit_blender()
                return None
            state=0
            return .05
    except Exception:
        traceback.print_exc()
        bpy.ops.wm.quit_blender()
bpy.app.timers.register(test,first_interval=6.5)
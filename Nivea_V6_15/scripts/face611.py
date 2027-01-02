"""6.11 | Nivea — portrait retarget on the existing head, aperture, lips and facial controls."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from atelier import *
from outline611 import *
assert str(s.get('Nivea Version','6.10')).endswith('6.10')
rest()
# Preserve topology, skin and expression deltas. Work only on the skin island in front of the ears.
def face_tree():
    bpy.context.view_layer.update()
    o=h.evaluated_get(dg);m=o.data
    a=get(m.attributes['621 | Brow shells'].data,'value',1,'bool')
    polys=[p.vertices[:] for p in m.polygons if p.material_index==0 and not a[p.vertices[0]]]
    return BVHTree.FromPolygons(world(o),polys)
def cast(tree,y,z):
    r=tree.ray_cast((212.,float(y),float(z)),(-1.,0.,0.),145.)[0]
    if r is None:raise ValueError(('skin registration',y,z))
    return r.x
brow=get(h.data.attributes['621 | Brow shells'].data,'value',1,'bool')
shell=set(j for p in h.data.polygons if p.material_index==0 for j in p.vertices)
isface=np.zeros(len(h.data.vertices),bool);isface[list(shell)]=True
g=mixcoords(h)
x,y,z=g.T;d=np.abs(y-C);sg=np.sign(y-C)
f=(isface&~brow)*smooth(89.,139.,x)*smooth(310,334,z)*smooth(371,341,z)
g[:,1]+=sg*(1.61*np.exp(-((z-332.)/10.2)**2)+1.24*np.exp(-((z-344.)/13.1)**2))*smooth(6,26,d)*f
g[:,2]+=.37*(1-smooth(315,332,z))*isface*smooth(118,147,x)*smooth(294,310,z)
newkey(h,'611 | Mandible • cheek return',g)
def style_brows():
    bt=face_tree();v=mixcoords(h)
    x,y,z=v[brow].T;d=abs(y-C)
    line=curve(d,[(10,382),(13,382.7),(17.8,383.4),(22,383.22),(25.4,383.03),(29.3,382.29),(32.6,381.18),(35.3,380.15),(38.09,378.66)])
    width=curve(d,[(10,1.8),(13,1.8),(18,2.99),(22,3.42),(25,2.97),(29.3,2.47),(33,1.96),(35,1.16),(38.09,1.)])
    u=d-1.16;z1=curve(u,[(9,377.48),(15,379.04),(21.5,380.18),(26,380.47),(32,379.79),(38,377.9)])+np.clip((z-line)/width,-.53,.53)*1.31
    y1=C+np.sign(y-C)*u
    newx=np.array([cast(bt,k,l) for k,l in zip(y1,z1)])+.145
    v[brow]=np.c_[newx,y1,z1]
    newkey(h,'611 | Lavender • brow shape',v)
style_brows()
# Evaluate actual skin both at rest and in full blink. Follow it through the entire blink.
hk=h.data.shape_keys
def skin_at(w):
    fs=[f for f in hk.animation_data.drivers if 'Stretch | Blink.' in f.data_path]
    for f in fs:f.mute=True
    for side in 'LR':hk.key_blocks['Stretch | Blink.'+side].value=w
    h.data.update();hk.update_tag();bpy.context.view_layer.update()
    return face_tree()
trees=[skin_at(w) for w in (0.,.5,1.)]
for f in hk.animation_data.drivers:
    if 'Stretch | Blink.' in f.data_path:f.mute=False
hk.update_tag();s.frame_set(1);bpy.context.view_layer.update()
def shade_head():
    v=mixcoords(h);x,y,z=v.T
    u=(y-C+59.)/118.;w=(z-300.)/118.
    vecattr(h.data,'611 | Portrait coordinates',np.c_[u,w,isface*smooth(96,133,x)])
    pigment=loadimg('611_Rice_petal.png','611 | Blush • rice petal')
    t=h.data.materials[0].node_tree;out=next(n for n in t.nodes if n.label=='Ink and pearl values').outputs[0]
    post=via(t,out);u=attr(t,'611 | Portrait coordinates',-2450,-5010)
    w=node(t,'SeparateXYZ','611 | Headroom',-2260,-5440);t.links.new(u.outputs['Vector'],w.inputs[0])
    p=imnode(t,'611 | Warm skin and orbital shadow',pigment,u.outputs['Vector'],-2220,-4980)
    b=mathnode(t,'611 | Cheeks','MULTIPLY',p.outputs['Alpha'],w.outputs['Z'],-1930,-5210)
    f=mathnode(t,'611 | Pigment strength','MULTIPLY',b,.415,-1710,-5180)
    c=mix(t,'611 | Porcelain',out,p.outputs[0],f,-1510,-5030,'MULTIPLY')
    c=mix(t,'611 | Penumbra',c,(.569,.649,.608,1.),b,-1460,-4700,'MULTIPLY')
    b=attr(t,'621 | Brow shells',-1540,-5350)
    ink=mix(t,'611 | Brow ink',c,(.215,.122,.324,1.),b.outputs['Fac'],-1290,-5070)
    post(ink)
shade_head()
iris=loadimg('611_Amethyst.png','611 | Amethyst • limbus caustics')
lash=loadimg('611_Mulberry.png','611 | Mulberry • line and canthus')
# Preserve the gaze controllers, their animated input drivers and aperture lookup. The new atlas has a full
# circumference around the iris, so it no longer needs a painted-iris-dependent clamp near the nose.
G=bpy.data.node_groups['590 | Head-space gaze • animated lookup']
gin=next(n for n in G.nodes if n.type=='GROUP_INPUT')
gout=next(n for n in G.nodes if n.type=='GROUP_OUTPUT')
for n in list(G.nodes):
    if n not in [gin,gout]:G.nodes.remove(n)
gin.location=(-600,0);gout.location=(510,0)
sx=mathnode(G,'611 | X 3.12 mm','MULTIPLY',gin.outputs[1],-.039,-376,-50)
sz=mathnode(G,'611 | Z 2.08 mm','MULTIPLY',gin.outputs[2],-.065,-376,-255)
c=node(G,'CombineXYZ','611 | Tangent travel',-135,-60);G.links.new(sx,c.inputs[0]);G.links.new(sz,c.inputs[1])
v=node(G,'VectorMath','611 | Offset both eyes',120,12);v.operation='ADD'
G.links.new(gin.outputs[0],v.inputs[0]);G.links.new(c.outputs[0],v.inputs[1]);G.links.new(v.outputs[0],gout.inputs[0])
def project(side,j,u,t,fwd):
    sg=1 if side=='L' else -1
    y=C+sg*u;z=Z+t
    # Pad outside the visible ink at the temple, where the face turns steeply.
    x=np.array([cast(trees[j],a,b) for a,b in zip(y,z)])+fwd
    return np.c_[x,y,z]
def storekey(o,k,p):
    q=local(o,p)
    if k==0:setar(o.data.vertices,'co',q)
    setar(o.data.shape_keys.key_blocks[k].data,'co',q);o.data.update()
def patch_uv(m,n,coords):
    a=m.uv_layers.get(n) or m.uv_layers.new(name=n,do_init=False)
    vid=get(m.loops,'vertex_index',1,'i')
    setar(a.data,'uv',coords[vid]);m.update()
def replace_img(m,img):
    t=m.node_tree;p=next(n for n in t.nodes if n.type=='TEX_IMAGE')
    p.image=img;p.extension='EXTEND';p.interpolation='Linear'
    return p,t
def anatomy(side):
    sg=1 if side=='L' else -1
    eye=s.objects['Lid | VRM aperture.'+side]
    ink=s.objects['Lid | VRM 02 | eyeliner.'+side]
    liner=s.objects['Lid | Inset.'+side]
    water=s.objects['Lid | Mucosa.'+side]
    p,t=replace_img(eye.data.materials[0],iris)
    x=np.linspace(A,B,105)
    for j,w in enumerate([0,.5,1]):
        low,up=frame(x,w)
        u=np.tile(x,30)
        z=np.linspace(low,up,30).ravel()
        point=project(side,j,u,z,.134)
        storekey(eye,j,point)
        patch_uv(eye.data,['Eye','Close 50','Close 100'][j],np.c_[(40+sg*(20+u-I))/80.,.5+z/32.])
        fade=np.sin(np.linspace(0,np.pi,105))**.47
        for ob,start,end,off in [(liner,up-.085*fade,up+.113*fade,.185),(water,low-.084*fade,low+.102*fade,.164)]:
            storekey(ob,j,project(side,j,np.tile(x,2),np.r_[start,end],off))
    # Separate ribbons follow the moving lid edges. UV follows distance to the rim rather than scaling the ink.
    cols=149;rows=(12,27)
    xx=np.linspace(4.72,40.97,cols)
    uv=[];faces=[];positions=[[] for _ in range(3)]
    for k,(r,lo,hi,zc,offset) in enumerate([(rows[0],.38,4.86,2.63,.251),(rows[1],5.21,17.74,6.8,.339)]):
        x,d=np.meshgrid(xx,np.linspace(lo,hi,r));x=x.ravel();d=d.ravel()
        uv.append(np.c_[(x-4)/38,d/18])
        for j,w in enumerate((0,.5,1)):
            rim=frame(x,w)[k]
            if k:rim+=.46*w*smooth(10.8,14.2,d)*(top(x)-shut(x))
            positions[j].append(project(side,j,x,rim+(d-zc),offset))
        for l in range(sum(rows[:k])*cols,(sum(rows[:k])+r-1)*cols,cols):
            for i in range(l,l+cols-1):
                q=(i,i+1,i+1+cols,i+cols);faces.append(q if sg==1 else q[::-1])
    m=bpy.data.meshes.new('611 | Paired liner ribbons.'+side)
    m.from_pydata(local(ink,np.concatenate(positions[0])).tolist(),[],faces);m.update()
    old=ink.data;mat=old.materials[0];ink.data=m;m.materials.append(mat)
    ink.vertex_groups.clear();gr=ink.vertex_groups.new(name='Head');gr.add(range(len(m.vertices)),1.,'REPLACE')
    patch_uv(m,'Eye',np.concatenate(uv))
    if old.users==0:bpy.data.meshes.remove(old)
    ink.shape_key_add(name='Basis',from_mix=False)
    for j,exp in [(1,'min(2*v,2-2*v)'),(2,'max(0,2*v-1)')]:
        ki=ink.shape_key_add(name='Blink '+str(50*j),from_mix=False)
        storekey(ink,j,np.concatenate(positions[j]));drive(ki,'value',[('v',hk,hk.key_blocks['Stretch | Blink.'+side].path_from_id('value'))],exp)
    p,t=replace_img(mat,lash)
    em=next(n for n in t.nodes if n.type=='EMISSION');tr=next(n for n in t.nodes if n.type=='MIX_SHADER')
    t.links.new(p.outputs[0],em.inputs[0]);t.links.new(p.outputs[1],tr.inputs[0])
    for n in list(t.nodes):
        if n.type in ('VALTORGB','ATTRIBUTE','MATH'):t.nodes.remove(n)
    sep=node(t,'SeparateXYZ','611 | Eye chart',-565,-350)
    t.links.new(next(n for n in t.nodes if n.type=='UVMAP').outputs[0],sep.inputs[0])
    vis=mathnode(t,'611 | Soft crease','SUBTRACT',sep.outputs['Y'],.603,-335,-357)
    cap=mathnode(t,'611 | Crease mask','MULTIPLY',vis,6.,-150,-357);cap.node.use_clamp=True
    val=node(t,'Value','611 | Blink loss',-141,-540)
    drive(val.outputs[0],'default_value',[('v',hk,hk.key_blocks['Stretch | Blink.'+side].path_from_id('value'))],'1-0.83*v')
    fade=mathnode(t,'611 | Crease fade','MULTIPLY',p.outputs[1],val.outputs[0],102,-363)
    alpha=mix(t,'611 | Travel',p.outputs[1],fade,cap,352,-360)
    t.links.new(alpha,tr.inputs[0])
    ink.visible_shadow=False
    for o in (eye,liner,water,ink):o['611 | Rig']='Head • 1.0   /   Face • Blink.'+side
for side in 'LR':anatomy(side)

# The near-side bang rolls back towards the glabella at its tip. Preserve all secondary-bone weights.
for n in [h.name,'V48 | Crown fringe','V410 | Part.R','V410 | Part.L','Silver filaments | Fringe','V48 | Left framing locks','V48 | Right framing locks','Silver filaments | Temple']:
    o=s.objects[n];a=mixcoords(o);x,y,z=a.T
    d=y-C
    lock=smooth(162.,172.,x)*smooth(392.,363.,z)*smooth(-17.,3.,d)*smooth(26.,14.,d)*smooth(339.,356.,z)
    hook=lock*smooth(376.5,362,z)
    side=smooth(383,358,z)*smooth(336.,354.,z)*smooth(15.,31.,d)*smooth(56,39,d)*smooth(145,151,x)
    if o==h:lock*=~isface;hook*=~isface;side*=~isface
    mask=smooth(161,170,x)*smooth(391,364,z)*smooth(-16,1,d)*smooth(24,12,d)*smooth(342,357,z)
    if o==h:mask*=~isface
    a[:,1]+=mask*(.8+.16*(z-371.))-side*1.18
    a[:,2]+=mask*(-1.1-.44*(d-2.))-.26*side
    if n=='V410 | Part.L':
        q=a.reshape(-1,18,3)
        centers=np.array([(169,26.5,408.3),(170.5,25.9,403.7),(171.77,23.7,398.7),(173.5,20.9,393.4),(175.2,18.55,387.3),(176.1,15.7,381.2),(176.8,12.9,375),(176.7,11.75,368.9),(176.1,10.7,363.9),(174.8,8.35,359.55),(173.65,5.28,356.78),(171.81,1.08,354.23)])
        centers[:,1]+=C
        for k in range(1,12):
            ring=q[20+k];old=ring-ring.mean(0)
            oldN=np.linalg.svd(old,full_matrices=False)[2][-1]
            if oldN[2]>0:oldN*=-1
            axis=centers[min(11,k+1)]-centers[k-1]
            rot=np.array(Vector(oldN).rotation_difference(Vector(axis)).to_matrix())
            sc=[1,1,1,1.02,1.07,1.15,1.2,1.32,1.41,1.64,1.9,1][k]
            ring[:]=centers[k]+(old@rot.T)*sc
        for _ in range(2):
            q[20:-1]=q[20:-1]*.48+.26*(q[19:-2]+q[21:])
        lock[:]=1
    if n=='V48 | Crown fringe':
        ii=np.arange(len(a));k=(ii>=330)&(ii<477)
        a[k,1]+=curve(ii[k],[(330,0),(416,1.1),(445,3.1),(458,3.41),(470,.51),(476,-3.1)])
        a[k,2]+=curve(ii[k],[(330,0),(416,.6),(445,-1.58),(458,-3.37),(470,-5.24),(476,-5.76)])
        k=(ii>=477)&(ii<660)
        a[k,1]-=smooth(558,660,ii[k])*4.4
        a[k,2]-=smooth(535,663,ii[k])*5.8
    if max(max(lock),max(side))>.01:newkey(o,'611 | Sidelock • eye framing',a)
anim=s.objects['Face | Animator']
anim['Breath']=0.0
anim.id_properties_ui('Breath').update(min=0.,max=1.,default=0.,description='6.11   默认闭唇轻笑  ·  1 微启唇   /   表情和口型自动优先')
for name in ['Mouth | recess, tooth arc and tongue','Mouth | vermilion border']:
    lip=name.endswith('border');o=s.objects[name];m=o.data
    old=m.shape_keys.key_blocks['V48 | Quiet smile']
    k=o.shape_key_add(name='611 | Rest • parted lips',from_mix=False)
    cur=world(o,get(old.data));basis=world(o,get(m.shape_keys.key_blocks[0].data))
    n=np.arange(len(cur));t=np.clip((basis[:,1]+12.97)/5.207,-1.,1.)
    y=-13.18+t*4.62
    bell=(1-t**2)**.64
    low=331.29+.363*t*t-.064*bell
    high=low+(.39+2.01*bell*(1-.033*t*t))
    if lip:
        topmask=n>=222;v=(n%6)*.2
        z=np.where(topmask,high+(-.035+.452*v)*bell,low-(-.027+.691*v)*bell)
        for ab in m.color_attributes:
            if ab.domain!='POINT':continue
            a=get(ab.data,'color',4)
            c=(np.where(topmask[:,None],np.array([.337,.075,.109]),np.array([.498,.132,.16]))*(1-v[:,None])+np.array([.668,.414,.40])*v[:,None])
            a[:,:3]=c;setar(ab.data,'color',a)
    else:
        v=np.clip(((n-1)%10)/9,0,1)
        z=low+(high-low)*v
        z[0]=low[0];z[371]=low[371]
        z[372:528]=high[372:528]-.004*((n[372:528]-372)%4)
        z[528:]=low[528:]+(.02+.24*((n[528:]-528)%6)/5.)*bell[528:]
        col=m.color_attributes['Nivea pigment'];a=get(col.data,'color',4)
        a[:372,:3]=np.array([.091,.036,.035])*(1-v[:372,None])**1.3+np.array([.011,.003,.006])
        a[528:,:3]=[.107,.034,.044];setar(col.data,'color',a)
    source=np.array([cast(trees[0],u,v) for u,v in zip(y,z)])+.93
    goal=np.c_[source,y,z]
    setar(k.data,'co',get(k.relative_key.data)+local(o,goal)-local(o,cur))
    f=next(f for f in m.shape_keys.animation_data.drivers if 'V48 | Quiet smile' in f.data_path)
    vs=[(v.name,v.targets[0].id,v.targets[0].data_path) for v in f.driver.variables]
    drive(k,'value',vs+[('breath',anim,'["Breath"]')],'breath*('+f.driver.expression+')')
    # Keep all original talking/sad controls above the relaxed smile. Do not move the lip away from its projection.
    smile=o.shape_key_add(name='611 | Gentle • resting smile',from_mix=False)
    idle=cur.copy();idle[:,1]=-13.18+6.53*t
    idle[:,2]+= .214*t*t-.065*bell
    if lip:
        idle[:,2]+=np.where(topmask, (.025+.105*v)*bell,(-.085-.066*v)*bell)
    else:
        idle[:372,2]+=(v[:372]-.5)*.135*bell[:372]
        idle[372:528,2]+=.058*bell[372:528]
        idle[528:,2]-=.06*bell[528:]
    idle[:,0]=np.array([cast(trees[0],u,vv) for u,vv in idle[:,1:]])+.96
    setar(smile.data,'co',get(smile.relative_key.data)+local(o,idle)-local(o,cur))
    drive(smile,'value',vs+[('breath',anim,'["Breath"]')],'(1-breath)*('+f.driver.expression+')')
    m.update()
patchtext('6.11 · Portrait',"""面部  /  Nivea 6.11
Face | Animator  →  Breath 0 默认闭唇微笑，调到 1 可微启唇。口型、情绪控制继承原版。
Head and hair | connected shell  →  Blink.L / Blink.R，AutoBlink 保留原时间曲线。眼线与睑缘独立跟随，眼珠通过材质中三个视线 UV 联动。
请使用材质预览或 Cycles。原模型与原配色可在 6.10 找回。
""")
finish(11,'Portrait • amethyst, floating strokes, flush, sculpted brows and closed smile')

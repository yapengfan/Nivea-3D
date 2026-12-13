"""Nivea 4.15, bound dress textures. No change to any original UV or garment topology."""
import bpy, numpy as np
from math import pi
from collections import Counter,defaultdict

def smooth(x,a,b):
    t=np.clip((x-a)/(b-a),0.,1.)
    return t*t*(3.-2.*t)
def atlas(name,width,height,xrange,zrange,boot=False):
    """Registered embroidery. R ground thread, G pearl, B shaded piping, A relief."""
    im=bpy.data.images.new(name,width=width,height=height,alpha=True)
    im.colorspace_settings.name='Non-Color'
    im.alpha_mode='CHANNEL_PACKED'
    data=np.zeros((height,width,4),'f')
    y=((np.arange(width,dtype='f')+.5)/width-.5)*2*xrange
    a=np.abs(y[None,:])
    for start in range(0,height,160):
        tile=data[start:start+160]
        z=zrange[0]+((np.arange(len(tile),dtype='f')[:,None]+start+.5)/height)*(zrange[1]-zrange[0])
        def pen(d,w,gate=1.,channel=0):
            f=smooth(np.abs(d),w+.09,w-.055)*gate
            np.maximum(tile[:,:,channel],f,out=tile[:,:,channel])
        def rangez(lo,hi):return smooth(z,lo-.55,lo+.55)*smooth(z,hi+.55,hi-.55)
        def circ(d,h,r,g=1.):
            dist=np.hypot(d,h)
            pen(dist,r+.28,g*.52)
            pen(dist,r,g,1)
            pen(dist,r+.55,g*.24,2)
        if boot:
            d=a-46.8
            w=np.abs(d)
            # Painted bevel around the V-shaped edge of the vamp and toe charm.
            gate=smooth(w,19,16)*smooth(z,-450,-456)
            edge=z+465.-.037*d*d
            pen(edge+.96,1.32,.30*gate,2)
            pen(edge,.44,gate)
            pen(edge+.49,.25,gate,1)
            pen(edge+1.54,.19,.79*gate*(np.cos(d*4.)>-.35))
            e=np.abs(z+482.3)+w*1.32
            pen(e-6.0,.44,.90)
            pen(e-5.25,.28,.93,1)
            pen(e-8.1,.19,.60)
            circ(w-6.25,z+482.3,.51,.91)
            pen(z+497.,.42,smooth(w,20.,14.)*.50)
        else:
            def links(d,t,gate,r,interval):
                u=(t+.5)%1.-.5
                q=np.abs(d)+2*r*np.abs(u)
                pen(d,r+1.45,gate*.19,2)
                pen(q-r,.46,gate*.97)
                pen(q-r,.19,gate*.95,1)
                pen(q-.61*r,.175,gate*.72)
                pen(np.abs(d)-r-.91,.18,gate*.5)
                pen(np.abs(d)-r-1.85,.15,gate*.43*(np.cos(t*16*pi)>.06))
                circ(d,u*interval,.53,gate)
            # Narrow double darts and looping silver lozenges.
            p=np.interp(z,[107,116,131,141,153,164,176,190],[35.4,34,32,30,31,33.5,38.4,42]).astype('f')
            links(a-p,(z-114.75)/15.5,rangez(107,189),3.15,15.5)
            dart=a-(42-.011*(z-217)**2)
            gate=rangez(188.5,249)
            pen(dart,1.27,.07*gate,2)
            pen(np.abs(dart)-.54,.18,.56*gate)
            pen(dart,.285,.94*gate,1)
            # Piped yoke, backstitches interrupted by pearl-centred diamond links.
            d=(z-(278.8-.797*a-.0008*a*a))*.76
            g=smooth(a,1,4)*smooth(a,55,49)
            pen(d-1.,3.85,g*.32,2)
            pen(d+1.5,.365,g*.94)
            pen(d+1,.315,g,1)
            pen(d-1.29,.224,g*.80)
            pen(d-1.75,.145,g*.83,1)
            pen(d,.19,g*(np.cos(a*4.2)>.10)*.70)
            d2=np.abs(d)+np.abs((a-10+6.1)%12.2-6.1)*.93
            pen(d2-2.82,.46,g)
            pen(d2-2.82,.19,g,1)
            pen(d2-1.68,.19,g*.68)
            circ((a-10+6.1)%12.2-6.1,d,.57,g)
            # Fine inset band follows the existing split high collar.
            top=311.-13.4*np.exp(-a/4.)
            delta=z-top
            g=smooth(a,.65,1.9)*smooth(a,20.7,17.75)*rangez(284,312)*smooth(delta,.3,-.35)
            pen(delta+2.35,2.38,g*.42,2)
            pen(delta+1.55,.43,g)
            pen(delta+2.08,.29,g,1)
            pen(delta+3.24,.165,g*(np.sin(a*4)>.1)*.64)
            pen(a-1.41,.25,g*.88)
            pen(a-1.88,.175,g,1)
            # Tone-on-tone diamond filigree on the upright neck panels.
            v=rangez(282,307)*smooth(a,1.,2.9)*smooth(a,18,15.8)*smooth(delta,-3,-5)
            x=abs(a-9.6)
            center=z-294.3
            q=np.abs(center)+x*1.38
            pen(q-9.,.26,.63*v)
            pen(q-8.35,.185,.92*v,1)
            pen(q-6.55,.16,.50*v)
            pen(q-3.,.19,.52*v)
            circ(x,center,.74,v*.84)
            pen(abs(z-172)+1.65*a-8,.29,rangez(162,182)*.68)
        tile[:,:,3]=np.maximum(tile[:,:,0]*.65,tile[:,:,1])
    im.pixels.foreach_set(data.ravel());im.update();im.pack()
    return im
def edging(o,idx,upper=False):
    """Closest free-border distances in the bind mesh, anchored to real boundary segments."""
    m=o.data
    p=np.asarray([v.co[:] for v in m.vertices])*1000.
    edges=Counter(e for f in m.polygons if f.material_index==idx for e in f.edge_keys)
    adj=defaultdict(set)
    for (a,b),n in edges.items():
        if n==1:adj[a].add(b);adj[b].add(a)
    loops=[];todo=set(adj)
    while todo:
        q=[todo.pop()]
        for a in q:
            for b in adj[a]:
                if b in todo:q.append(b);todo.remove(b)
        loops.append(q)
    chain=set(max(loops,key=len))
    verts=np.unique(np.array(list(edges)).ravel())
    distance=np.full(len(p),50.,'f')
    for (a,b),n in edges.items():
        if n!=1 or a not in chain: continue
        t=p[b]-p[a]
        r=p[verts]-p[a]
        k=np.clip(np.einsum('ij,j->i',r,t)/max(1e-7,t@t),0.,1.)
        distance[verts]=np.minimum(distance[verts],np.linalg.norm(r-k[:,None]*t,axis=1))
    key='415 | Free edge '+str(idx)
    a=m.attributes.get(key) or m.attributes.new(key,'FLOAT','POINT')
    a.data.foreach_set('value',distance)
    return key
def finish(mat,style,attr=None,detail=None):
    tree=mat.node_tree
    nodes={n.label:n for n in tree.nodes}
    bs=tree.nodes['Refined Surface']
    frame=tree.nodes.new('NodeFrame');frame.label='4.15   /   '+style+'    •    pearl silk, couching and cut edge'
    frame.location=(580.,-4410.)
    def new(typ,x,y,title=''):
        n=tree.nodes.new('ShaderNode'+typ);n.parent=frame;n.location=(x,y);n.label=title
        return n
    def bind(a,b):
        if isinstance(a,bpy.types.NodeSocket):tree.links.new(a,b)
        else:
            if b.is_linked:tree.links.remove(b.links[0])
            b.default_value=a
    def op(t,a,b,x,y):
        n=new('Math',x,y);n.operation=t
        bind(a,n.inputs[0]);bind(b,n.inputs[1]);return n.outputs[0]
    def mix(a,b,f,x,y,title):
        n=new('MixRGB',x,y,title)
        bind(f,n.inputs[0]);bind(a,n.inputs[1]);bind(b,n.inputs[2]);return n.outputs[0]
    def stripe(key,ranges,x,y):
        a=new('Attribute',x,y,key);a.attribute_name=key
        q=op('MULTIPLY',a.outputs['Fac'],.025,x+210,y)
        n=new('ValToRGB',x+401,y,'Rolled pearl piping')
        bind(q,n.inputs[0]);r=n.color_ramp
        r.interpolation='EASE'
        for e in r.elements:e.color=(0,0,0,1)
        for d,w,strength in ranges:
            for step,fac in [(-1.,0.),(-.43,strength),(.43,strength),(1.,0.)]:
                e=r.elements.new(.025*(d+w*step));e.color=fac,fac,fac,1
        return n.outputs[0]
    tones={'Train':(.922,.883,.986,1),'Ruche':(.854,.793,.965,1),'Sleeve':(.885,.83,.983,1),'Bodice':(.946,.897,.975,1),'Pump':(.934,.902,.997,1)}
    # Bound-space fibre roughness stays attached to the deforming garment.
    pos=new('TexCoord',-20,65,'Silk at rest')
    tex=new('TexNoise',190,65,'Microfibre')
    bind(pos.outputs['Generated'],tex.inputs['Vector'])
    tex.inputs['Scale'].default_value={'Train':690,'Ruche':520,'Bodice':950,'Pump':640,'Sleeve':155}[style]
    tex.inputs['Detail'].default_value=1.3
    silk=tones[style]
    albedo=mix(tuple(x*.965 for x in silk[:3])+(1.,),silk,tex.outputs[0],445,65,'Clean pearl substrate')
    bump=new('Bump',713,-225,'Woven relief')
    bind(.11,bump.inputs['Strength']);bind(.000036,bump.inputs['Distance']);bind(tex.outputs[0],bump.inputs['Height'])
    if detail:
        uv=new('UVMap',0,-480,'Halter / pump')
        uv.uv_map='Bridal | bind projection'
        ink=new('TexImage',208,-480,'Bound jacquard')
        ink.image=detail;ink.extension='CLIP'
        bind(uv.outputs[0],ink.inputs[0])
        col=new('SeparateColor',525,-480)
        bind(ink.outputs[0],col.inputs[0])
        albedo=mix(albedo,(.48,.35,.625,1),col.outputs[2],862,90,'Violet underlay')
        dark=col.outputs[0];bright=col.outputs[1];height=ink.outputs['Alpha']
    else:
        d=1. if style=='Train' else .65
        dark=stripe(attr,[(1.65*d,.50*d,.76),(3.0*d,.31*d,.51),(7.4*d,.31*d,.49)],0,-520)
        bright=stripe(attr,[(2.33*d,.46*d,1.),(7.96*d,.42*d,.90)],0,-830)
        if style=='Train':
            # Restore registered silk knot repeats, avoid reintroducing blurry pigment remnants.
            hem=nodes['Silver silk strand'].outputs[0]
            dark=op('MAXIMUM',dark,hem,827,-555)
        if style=='Sleeve':
            braid=stripe('Bridal | sleeve border',[(2.16,.53,.82),(3.88,.48,.71),(14.62,.39,.66),(16.0,.55,.79)],0,-1160)
            dark=op('MAXIMUM',dark,braid,827,-555)
        height=op('MAXIMUM',dark,bright,1080,-520)
    tone=(.246,.172,.338,1) if detail else (.371,.265,.507,1)
    albedo=mix(albedo,tone,dark,1130,90,'Silver thread shadow')
    albedo=mix(albedo,(1.,.994,1.,1),bright,1340,90,'Pearl return')
    seam=new('Bump',1360,-248,'Cut satin')
    bind(.00016,seam.inputs['Distance']);bind(.32,seam.inputs['Strength'])
    bind(height,seam.inputs['Height']);bind(bump.outputs[0],seam.inputs['Normal'])
    bind(seam.outputs[0],bs.inputs['Normal'])
    bind(albedo,bs.inputs['Base Color']);bind(albedo,nodes['Retain drawn lines in shadow'].inputs['Color'])
    metal=op('MULTIPLY',height,.35,1330,-548)
    bind(metal,bs.inputs['Metallic'])
    bind({'Train':.13,'Ruche':.035,'Bodice':.14,'Pump':.38,'Sleeve':.035}[style],bs.inputs['Coat Weight'])
    if 'Lining | fine silk' in nodes:
        lining=mix((.548,.435,.771,1),(.658,.556,.845,1),tex.outputs[0],1592,72,'Lavender inner silk')
        # Keep the face embroidery on the outside of the train. The inner layer has only braid edging.
        reverse=stripe(attr,[(1.7,.42,.42),(3.1,.33,.28)],0,-1690) if style=='Train' else dark
        lining=mix(lining,(.395,.307,.605,1),reverse,1822,72,'Reverse side thread')
        inside=nodes['Lining | fine silk']
        bind(lining,inside.inputs['Base Color'])
        bind(lining,nodes['Soft reflected colour'].inputs[0])
        bind(.54,inside.inputs['Roughness'])
def side_seams(body,shell):
    # Two disjoint fabric pockets on the outer bust were originally painted with
    # the shared skin swatch. Select by connectivity and bind-space bounds.
    m=body.data
    orig=m.materials.find('Refined | Painted porcelain and silk')
    idx=m.materials.find(shell.name)
    pos=np.asarray([v.co[:] for v in m.vertices])*1000
    adj=defaultdict(set)
    for f in m.polygons:
        if f.material_index!=orig:continue
        for a,b in f.edge_keys:adj[a].add(b);adj[b].add(a)
    hidden=set()
    for seed,n in ((2341,42),(5806,45)):
        q=[seed];found={seed}
        for a in q:
            for b in adj[a]:
                if b not in found:found.add(b);q.append(b)
        assert len(q)==n and np.all(pos[q,0]>141) and np.all(pos[q,2]>188)
        hidden.update(q)
    for f in m.polygons:
        if f.material_index==orig and f.vertices[0] in hidden:f.material_index=idx
    # Remove bleed left by the painted waist cord. A fitted line follows the skin
    # cutout under the two hip knots and ends under the existing princess seams.
    x,y,z=pos.T
    a=abs(y+12.22)
    inner=np.interp(z,[100,113,125,136,147,156],[47.,47.,46.,44.5,43.4,42.25])
    waist=np.maximum(inner-a,110.7-.021*(a-59.)**2-z)
    gate=smooth(x,103.,127.)*smooth(z,97.,103.)*smooth(z,162.,146.)*smooth(a,78.,67.)*smooth(a,31.,38.)
    for key,values in [('415 | Waist binding',waist*.04+.5),('415 | Waist coverage',gate)]:
        f=m.attributes.new(key,'FLOAT','POINT')
        f.data.foreach_set('value',values.astype('f'))
    mat=m.materials[orig].copy()
    mat.name='Bridal | Bound hip seam'
    where=len(m.materials)
    m.materials.append(mat)
    for f in m.polygons:
        if f.material_index==orig and np.any(gate[list(f.vertices)]>.0001):
            f.material_index=where
    nt=mat.node_tree
    def add(kind,x,y):
        a=nt.nodes.new('ShaderNode'+kind);a.location=(x,y);return a
    d=add('Attribute',1000,-2800);d.attribute_name='415 | Waist binding'
    q=add('Attribute',1000,-3080);q.attribute_name='415 | Waist coverage'
    dye=add('ValToRGB',1250,-2800)
    nt.links.new(d.outputs['Fac'],dye.inputs[0])
    ramp=dye.color_ramp;ramp.interpolation='EASE'
    ramp.elements[0].color=(.95,.767,.771,1.)
    ramp.elements[1].color=(.933,.889,.987,1.)
    for t,col in [(.436,(.919,.741,.754)),(.474,(.852,.708,.743)),(.499,(.677,.529,.688)),(.531,(.943,.897,.981)),(.562,(.927,.884,.977))]:
        e=ramp.elements.new(t);e.color=(*col,1)
    bs=nt.nodes['Refined Surface']
    e=next(n for n in nt.nodes if n.label=='Retain drawn lines in shadow')
    mix=add('MixRGB',1555,-2800);mix.label='415 | Remove waist ink spill'
    nt.links.new(q.outputs['Fac'],mix.inputs[0])
    nt.links.new(bs.inputs['Base Color'].links[0].from_socket,mix.inputs[1])
    nt.links.new(dye.outputs[0],mix.inputs[2])
    nt.links.new(mix.outputs[0],bs.inputs['Base Color'])
    nt.links.new(mix.outputs[0],e.inputs[0])
    for key in ('Normal','Metallic','Coat Weight','Roughness'):
        if bs.inputs[key].is_linked:nt.links.remove(bs.inputs[key].links[0])
    bs.inputs['Metallic'].default_value=.015
    bs.inputs['Coat Weight'].default_value=.032
    bs.inputs['Roughness'].default_value=.45
    m.update()

def apply():
    s=bpy.context.scene
    body=s.objects['GPT_Body_Hair_Costume']
    chest=atlas('415 | High collar • pearl and drawn thread',2304,3456,72,(98,316))
    toe=atlas('415 | Slipper • piping and diamonds',2048,1280,94,(-507,-390),True)
    def mat(tag):return bpy.data.materials['Bridal | '+tag]
    finish(mat('Guipure • princess seam'),'Bodice',detail=chest)
    finish(mat('Pump • soft patent'),'Pump',detail=toe)
    train=mat('Train • pearl satin')
    finish(train,'Train',edging(body,body.data.materials.find(train.name)))
    right=mat('Ruche • organza.R')
    finish(right,'Ruche',edging(body,body.data.materials.find(right.name)))
    finish(mat('Ruche • organza.L'),'Ruche',edging(s.objects['Dress | side cascade.L'],0))
    for lr in ('L','R'):edge=edging(s.objects['Sleeve | upper flounce.'+lr],0)
    finish(mat('Upper sleeve • organza'),'Sleeve',edge)
    side_seams(body,mat('Guipure • princess seam'))
    print('Couture 4.15',tuple(chest.size),tuple(toe.size),flush=True)

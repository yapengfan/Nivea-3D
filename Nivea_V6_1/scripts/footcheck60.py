"""Report shoe contacts and train hem heights in world scene units per clip.
Use -P footcheck60.py -- destination.json on either V5.9 or V6.0.
"""
import bpy,sys,numpy as np,json
from pathlib import Path

def points(ob,dg):
    o=ob.evaluated_get(dg)
    v=o.data.vertices
    p=np.empty((len(v),3),'f');v.foreach_get('co',p.ravel())
    mat=np.array(o.matrix_world)
    return p@mat[:3,:3].T+mat[:3,3]

def measure():
    s=bpy.context.scene
    body=s.objects['GPT_Body_Hair_Costume'];piping=s.objects['417 | Piping • train']
    dg=bpy.context.evaluated_depsgraph_get();s.frame_set(1)
    m=body.evaluated_get(dg).data
    assert len(m.vertices)==7022 and 'Pump' in m.materials[7].name
    subset=lambda index:np.unique([i for f in m.polygons if f.material_index==index for i in f.vertices])
    shoe,train=subset(7),subset(5)
    samples=[5038,4775,368,273]
    assert set(samples).issubset(shoe)
    base=points(body,dg)[samples]
    report=dict(file=Path(bpy.data.filepath).name,units='world space',floor=-.5,sample_points=samples,frames=616,clips=[])
    for first,last in [(1,120),(121,216),(217,312),(313,416),(417,520),(521,616)]:
        drift=[];height=[]
        for frame in range(first,last+1):
            s.frame_set(frame)
            p=points(body,dg)
            drift.append(np.linalg.norm((p[samples]-base)[:,:2],axis=1))
            height.append([p[shoe,2].min(),p[train,2].min(),points(piping,dg)[:,2].min(),*p[samples,2]])
        clearance=np.asarray(height)+.5
        report['clips'].append(dict(first=first,last=last,peak_xy=float(np.max(drift)),sole_min=float(clearance[:,0].min()),sole_max=float(clearance[:,0].max()),hem_min=float(clearance[:,1:3].min()),hem_max=float(clearance[:,1:3].max()),four_point_peak_gap=float(clearance[:,3:].max())))
    return report
if __name__=='__main__':
    results=measure()
    print('CONTACT',results['file'], max(c['peak_xy'] for c in results['clips']),min(c['hem_min'] for c in results['clips']))
    Path(sys.argv[sys.argv.index('--')+1]).write_text(json.dumps(results,indent=2),encoding='utf8')

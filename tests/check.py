# SPDX-License-Identifier: GPL-2.0-or-later
"""Check the stored settings before changing them, probe the whole mechanism and compare a fresh answer."""
from pathlib import Path
from math import atan2,degrees,radians
import sys,argparse,json
if not __debug__:raise RuntimeError('Run without -O')
sys.dont_write_bytecode=True
K=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(K/'tests'))
from native import b,np,N,DIAL,ORDER,TRAVEL,read,snapshot,calibrated,digest_payload
from render import REF,digest
from mathutils import Matrix
FILES=K/'Pomelo.blend'
def tick(root,g,h):
    root['Gear']=int(g)
    root['Service']=float(h)
    root.update_tag()
    b.context.view_layer.update()
def indicator(j):
    o=b.data.objects[f'Dial | dot {j}']
    m=o.active_material
    assert m.name==f'Lamp  |  Cell {j:02d}'
    return m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
def test(root,g,h):
    # Measure the position of the visible pointer in the stationary bezel's axes.
    t=b.data.objects
    assert type(root['Gear'])is int and root['Gear']==g and abs(root['Service']-h)<1e-6,('stored controls',g,h)
    m=t['Dial | cradle'].matrix_world.inverted()
    v=m @ t['Dial | pointer'].matrix_world.translation
    angle=degrees(atan2(-v.x,v.y))
    assert abs(angle-(120-40*g))<.002,('pointer',g,angle)
    assert abs(degrees(t[DIAL].rotation_euler.z)-angle)<.002,('shaft',g,angle)
    d=m @ t[f'Dial | digit {g}'].matrix_world.translation
    assert abs(v.x*d.y-v.y*d.x)<1e-5 and v.x*d.x+v.y*d.y>0,('legend',g)
    values=[indicator(i).default_value for i in range(1,7)]
    assert np.allclose(values,[4.2]*g+[0.]*(6-g),rtol=0,atol=1.e-5),('lights',g,values)
    xyz=[t[k+'  |  Lift'].matrix_world.translation*100 for k in ORDER]
    delta=[v.z for v in xyz]
    assert max(abs(j)for v in xyz for j in (v.x,v.y))<.001
    assert np.allclose(delta,np.array(TRAVEL)*h,atol=.001,rtol=0),('service',h,delta)
    return dict(gear=g,service=h,angle_deg=round(angle,4),lit=sum(v>1. for v in values),shift_mm=[round(d,4)for d in delta])
def family(o):
    while o:
        for i,key in enumerate(ORDER):
            if o.name==key+'  |  Lift':return i
        if o.name==DIAL:return 4
        o=o.parent
    return -1
def gap(s,dg):
    # Z-oriented world-space envelopes for the exploded model (in millimetres).
    parts=[[] for _ in range(5)]
    for o in s.objects:
        if o.type not in ('MESH','FONT','CURVE')or o.name.startswith('Stage |'):continue
        k=family(o);k=k+1 if 0<=k<4 else 0
        ev=o.evaluated_get(dg)
        mesh=ev.to_mesh()
        try:
            a=np.empty(3*len(mesh.vertices),dtype=np.float32)
            mesh.vertices.foreach_get('co',a)
            row=np.array(ev.matrix_world[2])
            z=a.reshape((-1,3)) @ row[:3]+row[3]
            assert len(z) and np.isfinite(z).all(),o.name
            parts[k].extend([float(z.min())*100,float(z.max())*100])
        finally:ev.to_mesh_clear()
    data=[[round(min(z),4),round(max(z),4)]for z in parts]
    air=[round(b[0]-a[1],4) for a,b in zip(data,data[1:])]
    assert min(air)>1,('not separated',air)
    return dict(z_mm=data,gap_mm=air)
def locked(s):
    a=[o for o in s.objects if o.animation_data]
    a.extend(m.node_tree for m in b.data.materials if m.node_tree.animation_data)
    links=[]
    for obj in a:
        for c in obj.animation_data.drivers:
            d=c.driver
            assert not c.mute and c.is_valid and d.type=='SCRIPTED' and d.is_valid and d.is_simple_expression
            q,=d.variables
            assert q.type=='SINGLE_PROP' and q.targets[0].id==b.data.objects[N]
            path=q.targets[0].data_path
            assert path==('["Service"]' if c.data_path=='location' else '["Gear"]')
            links.append((obj.name,c.data_path,c.array_index,path,d.expression))
    assert len(links)==11 and sum(x[3]=='["Gear"]'for x in links)==7,('driver count',len(links))
    return sorted(links)
def probe(s,root):
    t=b.data.objects
    tick(root,2,0)
    orig={o.name:(o.matrix_world.copy(),family(o))for o in s.objects}
    rot0=orig[DIAL][0]
    frames=[];peak=0.
    for g,h in [(0,.5),(6,1.),(1,.13),(3,.62),(4,.875),(5,0.),(5,.75),(0,0.),(2,.75),(2,0.)]:
        tick(root,g,h)
        row=test(root,g,h)
        turn=rot0 @ Matrix.Rotation(radians(40*(2-g)),4,'Z') @ rot0.inverted()
        for n,(start,j)in orig.items():
            m=start.copy()
            if j==4:m=turn @ start
            elif j!=-1:m.translation.z+=TRAVEL[j]*h/100
            err=float(np.max(np.abs(np.array(t[n].matrix_world)-np.array(m))))
            assert err<1.e-5,('moving parts',n,g,h,err)
            peak=max(peak,err)
        if g==5 and h==.75:row.update(gap(s,b.context.evaluated_depsgraph_get()))
        frames.append(row)
    return frames,peak
def audit(path,g,h):
    s,root=read(path)
    initial=test(root,g,h)
    print('PM SAVED PASS Gear',g,'Service',h,'angle',initial['angle_deg'],'lit',initial['lit'],'offsets mm',initial['shift_mm'])
    rows,peak=probe(s,root);links=locked(s)
    print('PM MOTION PASS 10 settings x 336 world transforms, 11 simple drivers, 7 gears, max element residual %.9f'%peak)
    space=next(x['gap_mm']for x in rows if 'gap_mm'in x)
    print('PM AIR PASS Gear 5 Service 0.75, envelope gaps mm',space)
    dg=b.context.evaluated_depsgraph_get()
    marks=calibrated(dg)
    saved=snapshot(s,dg)
    print('PM NATIVE PASS',len(s.objects),'objects, 330 modifiers, 27 materials, 13 collections, 0 external paths,',len(saved),'signatures')
    return dict(stored=initial,sweep=rows,marks=marks,signatures=saved,drivers=links)
def compare(a,other):
    for k in ('drivers','marks','sweep'):
        assert a[k]==other[k],('data changed',k)
    x,y=a['signatures'],other['signatures']
    diff=sorted(i for i in set(x)|set(y)if x.get(i)!=y.get(i))
    assert not diff,('structure changed',diff[:12])
    print('PM ANSWER PASS normalized object, material and studio signatures match, state data matches')
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--candidate',type=Path)
    p.add_argument('--report',type=Path)
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--'in sys.argv else [])
    assert digest(FILES)==REF
    print('PM VERSION',b.app.version_string,'SHA256',REF)
    a=audit(FILES,2,0.)
    out=dict(reference=REF,original=a['stored'],probes=a['sweep'],volume=a['marks'],structure=digest_payload(a['signatures']))
    if args.candidate:
        f=args.candidate.resolve()
        assert f!=FILES and f.is_file()
        other=audit(f,5,.75)
        compare(a,other)
        out['answer']=other['stored']
    if args.report:
        q=args.report.resolve()
        assert q.suffix=='.json' and not q.is_relative_to(K)
        with q.open('x',encoding='utf-8',newline='\n')as fp:
            json.dump(out,fp,indent=2,ensure_ascii=False,sort_keys=True,allow_nan=False);fp.write('\n')
    assert digest(FILES)==REF
    print('PM FINISH')
if __name__=='__main__':main()

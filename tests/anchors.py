# SPDX-License-Identifier: GPL-2.0-or-later
"""Project the annotations from the native objects and exercise three unapplied modifiers."""
import sys,json,re
from pathlib import Path
if not __debug__:raise RuntimeError('Run without -O')
sys.dont_write_bytecode=True
K=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(K/'tests'))
from check import read,FILES,tick,b,digest,REF,np
from render import SHOTS
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
assert digest(FILES)==REF
s,h=read(FILES)
t=b.data.objects
result={}
def pos(v):
    q=world_to_camera_view(s,s.camera,v)
    assert q.z>0 and 0<q.x<1 and 0<q.y<1
    return [round(100*q.x,4),round(100*(1-q.y),4)]
def local(name,pt):
    return pos(t[name].matrix_world @ Vector(pt))
for name,(cam,x,y,g,u)in SHOTS.items():
    s.camera=t[cam];s.render.resolution_x=x;s.render.resolution_y=y
    tick(h,g,u)
    if name=='parts':
        result['pins']=[local('Cartridge | top trim',(.48,-.42,1.721)),local('Grip | tangent',(0,-.095,.13)),
            local('Lid | enamel dome',(.625,-.494,3.95)),local('Cap | amber gauge',(.215,-.132,4.133))]
    elif name=='portrait':
        p=[]
        for i in range(100,1751,50):
            o=t[f'Graduation | {i:04d} ml']
            p.append(pos(o.matrix_world @ o.data.splines[0].points[-1].co.xyz))
        result['scale']=p
    elif name in ('dial','five'):
        result[name]=[local('Dial | index light',(0,0,0))]+[local(f'Dial | dot {i}',(0,0,0)) for i in range(1,7)]
    else:
        result['blade']=[local(k+' | twin blades',t[k+' | twin blades'].data.vertices[-1].co)for k in ('Lift','Sweep')]
ui=(K/'catalog.js').read_text(encoding='utf8')
def data(k):return json.loads(re.search(r'const '+k+r'=(\[.*?\]);',ui)[1])
for key,src in [('positions','scale'),('parts','pins')]:
    assert np.allclose(data(key),result[src],rtol=0,atol=.001),key
print('PM PROJECTION PASS 34 marks and 4 assembly anchors')
assert all(max(abs(a-b)for a,b in zip(i,j))<.001 for i,j in zip(result['dial'][1:],result['five'][1:]))
print('PM DIAL PASS lamp centers fixed and index moves from',result['dial'][0],'to',result['five'][0])
print('PM BLADE PASS tip projections',result['blade'])
# Projected lamp centers are also checked against the supplied RGB images, not
# only shader values. The RGB buffers returned by Blender start at the bottom.
for label,n in [('dial',2),('five',5)]:
    im=b.data.images.load(str(K/'media'/(label+'.png')),check_existing=False)
    im.colorspace_settings.name='Non-Color'
    w,h=im.size
    assert (w,h)==(2000,1228)
    rgb=np.empty(w*h*4,dtype=np.float32)
    im.pixels.foreach_get(rgb)
    rgb=rgb.reshape((h,w,4))[::-1,:,:3]
    readings=[]
    for x,y in result[label]:
        cx,cy=round(x*w/100),round(y*h/100)
        tile=rgb[cy-3:cy+4,cx-3:cx+4,:]
        assert tile.shape==(7,7,3)
        readings.append(tuple(int(round(v)) for v in tile.mean(axis=(0,1))*255))
    assert all(r>=236 and g>=195 and b0>=153 for r,g,b0 in readings[:1+n])
    assert all(r<185 and g<80 and b0<40 for r,g,b0 in readings[1+n:])
    print('PM PIXELS PASS',label,'pointer and 6 lamp RGB means',readings)
    b.data.images.remove(im)
s,ctrl=read(FILES)
def nverts(o):
    b.context.view_layer.update()
    return len(o.evaluated_get(b.context.evaluated_depsgraph_get()).data.vertices)
for name in ['Lift | twin blades','Sweep | twin blades','Dial | grip flute']:
    o=b.data.objects[name]
    m=o.modifiers[-1];a=m.count
    assert m.type=='ARRAY' and not m.use_merge_vertices
    n=nverts(o)
    m.count=a-1
    small=nverts(o)
    assert n*(a-1)==small*a and 0<small<n
    m.count=a
    assert nverts(o)==n
    print('PM ARRAY PASS',name,a,'to',a-1,'to',a,'vertices',n,small,n)
assert digest(FILES)==REF

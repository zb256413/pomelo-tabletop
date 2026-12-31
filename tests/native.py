# SPDX-License-Identifier: GPL-2.0-or-later
"""Scene invariants. Geometry and shading are compared after resetting the two editable controls."""
import bpy as b, numpy as np
from collections import Counter
from mathutils.bvhtree import BVHTree
from math import hypot,pi
from hashlib import sha256
import json
N='POMELO  |  Controls'
DIAL='Dial | rotor'
ORDER=('Cartridge','Vessel','Lid','Cap')
TRAVEL=(60.,150.,220.,280.)
def read(f):
    assert f.is_file() and f.suffix=='.blend'
    assert 'FINISHED'in b.ops.wm.open_mainfile(filepath=str(f.resolve()),load_ui=False,use_scripts=False)
    s=b.context.scene
    assert s.name=='POMELO  |  Countertop mixer'
    assert not list(b.utils.blend_paths()) and not any([b.data.libraries,b.data.images,b.data.texts,b.data.actions,b.data.sounds,b.data.armatures,b.data.node_groups])
    assert len(b.data.scenes)==1 and s.unit_settings.system=='METRIC' and abs(s.unit_settings.scale_length-.1)<1e-6
    assert (s.render.engine,s.cycles.samples,s.cycles.max_bounces,s.cycles.transmission_bounces)==('CYCLES',72,16,14)
    assert s.camera.name=='01 | Portrait' and (s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage)==(1680,2000,100)
    assert len(b.data.objects)==len(s.objects)==336 and len(b.data.meshes)==210 and len(b.data.curves)==95
    assert Counter(o.type for o in s.objects)==dict(MESH=210,CURVE=53,FONT=42,EMPTY=19,LIGHT=7,CAMERA=5)
    assert len(b.data.materials)==27 and len(b.data.collections)==13 and len(b.data.fonts)==1
    assert sum(len(m.node_tree.nodes)for m in b.data.materials)==88
    assert all(o.visible_get() and not o.hide_render and not o.constraints for o in s.objects)
    assert not any(c.hide_render or c.hide_viewport for c in b.data.collections)
    assert Counter(m.type for o in s.objects for m in o.modifiers)==dict(BEVEL=157,WEIGHTED_NORMAL=157,ARRAY=11,SUBSURF=3,SOLIDIFY=2)
    assert all(m.show_render and m.show_viewport for o in s.objects for m in o.modifiers)
    assert sum(len(m.vertices)for m in b.data.meshes)==72334 and sum(len(m.polygons)for m in b.data.meshes)==66429
    for name,count in [('Dial | grip flute',92),('Cartridge | rib',80),('Dock | clutch tooth',8),('Lift | twin blades',2),('Sweep | twin blades',2)]:
        m=b.data.objects[name].modifiers[-1]
        assert m.type=='ARRAY' and m.count==count and m.use_object_offset and m.offset_object
    root=b.data.objects[N]
    for k,n in [('Gear',6),('Service',1.)]:
        a=root.id_properties_ui(k).as_dict()
        assert (a['min'],a['max'])==(0,n)
    return s,root

def geo(o,dg):
    q=o.evaluated_get(dg);me=q.to_mesh()
    try:
        v=[tuple(q.matrix_world @ k.co) for k in me.vertices]
        f=[tuple(k.vertices)for k in me.polygons]
    finally:q.to_mesh_clear()
    return v,f

def calibrated(dg):
    # Estimate taper from two actual rings of the editable interior. Marks use an
    # ideal truncated cone up to 1750 mL. No attempt to infer fill with blades inside.
    cup=b.data.objects['Vessel | fluted borosilicate']
    raw=[tuple(cup.matrix_world @ v.co) for v in cup.data.vertices]
    def minimum(z):
        rr=sorted(hypot(a,b)for a,b,c in raw if abs(c-z)<1e-5)
        assert len(rr)>=192 and rr[191]-rr[0]<1e-5
        return sum(rr[:192])/192
    r1=minimum(2.14);r2=minimum(3.31)
    slope=(r2-r1)/(3.31-2.14)
    r0=r1-slope*(2.14-1.825)
    assert abs(r0-.538)<1e-6 and abs(slope-.096)<1e-6
    table=[];top=0
    def tree(o):return BVHTree.FromPolygons(*geo(o,dg))
    glass=tree(cup)
    marks=[o for o in b.data.objects if o.name.startswith(('Scale |','Graduation |'))]
    assert len(marks)==64
    for o in marks:
        assert glass.overlap(tree(o)),('detached printing',o.name)
    for size in range(100,1751,50):
        m=b.data.objects['Graduation | %04d ml'%size]
        z=[(m.matrix_world @ p.co.xyz).z for p in m.data.splines[0].points]
        assert max(z)-min(z)<1e-6 and min(z)>top
        top=z[0];h=top-1.825;r3=r0+slope*h
        volume=1000*pi*h*(r0*r0+r0*r3+r3*r3)/3
        assert abs(volume-size)<.001,(size,volume)
        table.append((size,round(top*100,6),round(volume,6)))
        if not size%250:
            for i,k in enumerate(str(size)[::-1]):
                o=b.data.objects[f'Scale | {size} | {i}']
                assert o.data.body==k and abs(o.matrix_world.translation.z-top)<1e-6
    for k in ['Lift','Sweep']:
        assert not glass.overlap(tree(b.data.objects[k+' | twin blades'])),('blade and glass',k)
    inv=b.data.objects['Grip | tangent'].matrix_world.inverted()
    from mathutils import Vector
    for name in ['Grip | enamel bow','Grip | inner warm seam']:
        points=[inv @ Vector(p)for p in geo(b.data.objects[name],dg)[0]]
        r=[hypot(p.x,p.y) for p in points if -.35<p.z<.35]
        assert r and max(r)<.097,('grip core protrusion',max(r))
    print('PM SCALE PASS',len(table),'volume marks, 64 printing contacts, max nominal residual %.6f mL'%max(abs(v-u)for u,_,v in table))
    print('PM FIT PASS blade surface clear of glass, grip core inside middle sleeve')
    return table

def digest_payload(z):
    return sha256(json.dumps(z,allow_nan=False,sort_keys=True,separators=(',',':')).encode('utf8')).hexdigest()
def pack(v):
    if v is None or isinstance(v,(bool,int,str)):return v
    if isinstance(v,float):return round(v,7)
    if hasattr(v,'name'):return v.name
    return [pack(z)for z in v]
def attrs(o,keys):
    return {k:pack(getattr(o,k))for k in keys.split()if hasattr(o,k)}
def flat(col,prop,n,f='f'):
    a=np.empty(n*len(col),dtype='<f4' if f=='f'else'<i4')
    col.foreach_get(prop,a)
    if f=='f':
        assert np.isfinite(a).all()
        a=np.rint(a.astype(float)*1e6).astype('<i8')
    return sha256(a.tobytes()).hexdigest()
def topology(m):
    return [flat(m.vertices,'co',3),flat(m.loops,'vertex_index',1,'i'),flat(m.polygons,'loop_start',1,'i'),
        flat(m.polygons,'material_index',1,'i'),[int(x.use_smooth)for x in m.polygons]]
def shading(tree):
    nodes=[]
    for k in sorted(tree.nodes,key=lambda n:n.name):
        v=attrs(k,'name bl_idname mute type operation blend_type distribution noise_dimensions normalize is_active_output')
        if hasattr(k,'color_ramp'):
            v['ramp']=[k.color_ramp.interpolation,[(pack(p.position),pack(p.color))for p in k.color_ramp.elements]]
        v['inputs']=[(i.identifier,pack(getattr(i,'default_value',None))) for i in k.inputs]
        nodes.append(v)
    links=sorted((l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier,bool(l.is_muted))for l in tree.links)
    assert all(l.is_valid for l in tree.links)
    return digest_payload([nodes,links])
def snapshot(s,dg):
    section={}
    for o in s.objects:
        a=attrs(o,'name type parent matrix_world matrix_parent_inverse visible_camera visible_shadow visible_transmission')
        a['location']=sorted(c.name for c in o.users_collection)
        a['mats']=[v.material.name if v.material else '' for v in o.material_slots]
        a['mod']=[attrs(m,'name type count width segments thickness limit_method angle_limit levels render_levels offset use_even_offset use_relative_offset use_constant_offset constant_offset_displace use_object_offset offset_object use_clamp_overlap use_only_vertices mode weight keep_sharp')for m in o.modifiers]
        if o.data:
            a['data']=attrs(o.data,'name body size space_character font extrude bevel_depth bevel_resolution align_x align_y dimensions resolution_u lens sensor_width sensor_fit clip_start clip_end energy color shape size_y spread shift_x shift_y')
        if o.type=='MESH':a['base']=topology(o.data)
        if o.type in ('CURVE','FONT','MESH'):
            ev=o.evaluated_get(dg);me=ev.to_mesh()
            try:a['shape']=topology(me)
            finally:ev.to_mesh_clear()
        section['Object / '+o.name]=digest_payload(a)
    for m in b.data.materials:
        section['Finish / '+m.name]=shading(m.node_tree)
    section['Studio']=digest_payload([shading(s.world.node_tree),attrs(s.view_settings,'view_transform look exposure gamma'),
       attrs(s.cycles,'seed samples max_bounces diffuse_bounces glossy_bounces transmission_bounces use_denoising adaptive_threshold'),
       attrs(s.render,'resolution_x resolution_y resolution_percentage film_transparent')])
    return section

# SPDX-License-Identifier: GPL-2.0-or-later
"""Optional low priority runner. Render only the Pomelo project to a new directory."""
from pathlib import Path
import argparse,hashlib,sys,binascii,time
import bpy as b
K=Path(__file__).resolve().parents[1]
REF='039adb222c6c355d1510304da670a08b25e9fc30c51d7b126337bcdf804fa53f'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def png(path,x,y):
    # Blender writes textual path and stamp fields even if the visual stamp is off.
    b=path.read_bytes();sig=bytes.fromhex('89504e470d0a1a0a')
    assert b[:8]==sig and b[12:16]==b'IHDR' and b[16:24]==x.to_bytes(4,'big')+y.to_bytes(4,'big') and b[24:26]==bytes([8,2])
    pos=8;chunks=[sig];kinds=[];stored=0
    while pos<len(b):
        n=int.from_bytes(b[pos:pos+4],'big');kind=b[pos+4:pos+8]
        end=pos+12+n
        assert end<=len(b)
        assert (binascii.crc32(b[pos+4:end-4])&0xffffffff)==int.from_bytes(b[end-4:end],'big')
        if kind in (b'IHDR',b'IDAT',b'IEND',b'sRGB',b'gAMA',b'cHRM',b'pHYs'):
            chunks.append(b[pos:end]);kinds.append(kind)
            if kind==b'IDAT':stored+=n
        else:assert kind[0]&32
        pos=end
    assert kinds[0]==b'IHDR' and kinds[-1]==b'IEND' and stored>10000
    clean=b''.join(chunks)
    if clean!=b:
        new=path.with_suffix('.clean')
        with new.open('xb')as f:f.write(clean)
        new.replace(path)
    return digest(path)
SHOTS={
    'portrait':('01 | Portrait',1680,2000,2,0.),
    'dial':('02 | Controls',2000,1228,2,0.),
    'five':('02 | Controls',2000,1228,5,0.),
    'parts':('03 | Assembly',1472,2116,5,.75),
    'blade':('04 | Blade',1848,1428,5,1.),
}
def render(dest,order):
    if not __debug__:raise RuntimeError('Run without optimization.')
    source=K/'Pomelo.blend'
    assert digest(source)==REF
    assert not dest.exists() and not dest.is_relative_to(K),'Use a new directory outside the kit'
    assert 'FINISHED' in b.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
    s=b.context.scene;ctr=b.data.objects['POMELO  |  Controls']
    assert (s.name,s.render.engine,s.cycles.samples)==('POMELO  |  Countertop mixer','CYCLES',72)
    assert not b.utils.blend_paths() and not b.data.libraries and not b.data.texts
    assert (s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage)==(1680,2000,100)
    assert ctr['Gear']==2 and ctr['Service']==0
    s.cycles.device='CPU';dest.mkdir()
    print('PM RENDER',b.app.version_string,'Cycles CPU',s.cycles.samples,'samples cap',len(order),'views',flush=True)
    for name in order:
        cam,x,y,g,h=SHOTS[name]
        ctr['Gear']=g;ctr['Service']=h;ctr.update_tag()
        s.camera=b.data.objects[cam];s.render.resolution_x=x;s.render.resolution_y=y
        b.context.view_layer.update()
        assert abs(b.data.objects['Cap  |  Lift'].location.z-2.8*h)<1e-5
        assert abs(b.data.objects['Dial | rotor'].rotation_euler.z*57.29577951308232-120+40*g)<1e-4
        f=dest/(name+'.png');assert not f.exists()
        s.render.filepath=str(f)
        start=time.monotonic()
        assert 'FINISHED' in b.ops.render.render(write_still=True)
        key=png(f,x,y)
        print('PM IMAGE',name,x,y,g,h,key,f.stat().st_size,'%.2fs'%(time.monotonic()-start),flush=True)
    assert digest(source)==REF
if __name__=='__main__':
    if '--'not in sys.argv:raise SystemExit('Arguments after -- are required.')
    q=argparse.ArgumentParser()
    q.add_argument('--dest',type=Path,required=True)
    q.add_argument('--views',default=','.join(SHOTS),help='comma-separated keys')
    args=q.parse_args(sys.argv[sys.argv.index('--')+1:])
    order=args.views.split(',')
    assert all(k in SHOTS for k in order)and len(set(order))==len(order)
    render(args.dest.resolve(),order)

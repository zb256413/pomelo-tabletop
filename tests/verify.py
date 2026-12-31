"""Verify the file set, PNG containers, measurements and control probes with the standard library."""
from pathlib import Path
import hashlib,re,json,binascii,math
if not __debug__:raise RuntimeError('Run without -O')
K=Path(__file__).resolve().parents[1]
MEDIA=K/'media'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def inventory():
    found=set()
    for ln in (K/'SHA256SUMS.txt').read_text(encoding='utf8').splitlines():
        key,n=ln.split('  ',1)
        p=K/n
        assert p.resolve()==p and p.resolve().is_relative_to(K) and p.is_file() and n not in found
        assert re.fullmatch('[a-zA-Z0-9_./-]+',n) and key==sha(p),n
        found.add(n)
    assert sum(n.endswith('.blend')for n in found)==1 and sum(n.endswith('.png')for n in found)==5
    assert not any(n.endswith('.mp4')for n in found)
    print('SHA256 PASS',len(found),'listed files')
def check_png(p,x,y):
    data=p.read_bytes()
    assert data[:8]==bytes.fromhex('89504e470d0a1a0a') and data[16:26]==x.to_bytes(4,'big')+y.to_bytes(4,'big')+bytes([8,2])
    at=8;seen=[]
    while at<len(data):
        size=int.from_bytes(data[at:at+4],'big');name=data[at+4:at+8]
        nxt=at+size+12
        assert nxt<=len(data)
        assert name in (b'IHDR',b'IDAT',b'IEND',b'sRGB',b'gAMA',b'cHRM',b'pHYs')
        assert binascii.crc32(data[at+4:nxt-4])==int.from_bytes(data[nxt-4:nxt],'big')
        seen.append(name);at=nxt
    assert seen[0]==b'IHDR'and seen[-1]==b'IEND'and b'IDAT'in seen
def views():
    shots={'portrait':(1680,2000),'parts':(1472,2116),'blade':(1848,1428),'dial':(2000,1228),'five':(2000,1228)}
    run=(K/'evidence/run.txt').read_text(encoding='utf8')
    for name,(w,h)in shots.items():
        addr=MEDIA/(name+'.png')
        check_png(addr,w,h)
        row,=[r for r in run.splitlines() if r.startswith('PM IMAGE '+name+' ')]
        assert row.split()[3:5]==[str(w),str(h)]
        assert sha(addr)==row.split()[7] and addr.stat().st_size==int(row.split()[8])
    assert sha(MEDIA/'dial.png')!=sha(MEDIA/'five.png')
    print('PNG PASS 5 RGB8 views, all chunks, CRC and render log')
def figures():
    info=json.loads((K/'evidence/bench.json').read_bytes())
    ui=(K/'catalog.js').read_text(encoding='utf8')
    assert info['reference']==sha(K/'Pomelo.blend')
    assert len(info['volume'])==34
    assert json.loads(re.search(r'const marks=(\[.*?\]);',ui)[1])==info['volume']
    last=0;old=None
    for m,(v,height,w)in zip(range(100,1751,50),info['volume']):
        x=(height-182.5)/100
        radius=.538+.096*x
        size=math.pi/3*1000*x*(radius*radius+radius*.538+.538**2)
        assert m==v and abs(size-m)<.001 and abs(w-v)<.001 and height>last
        if old is not None:assert height-last<old
        if last:old=height-last
        last=height
    assert len(info['probes'])==10
    assert {q['gear'] for q in info['probes']}==set(range(7))
    for q in [info['original'],info['answer'],*info['probes']]:
        assert q['lit']==q['gear'] and 0<=q['lit']<=6
        assert abs(q['angle_deg']-120+40*q['gear'])<.002
        assert len(q['shift_mm'])==4
        assert all(abs(a-q['service']*b)<.001 for a,b in zip(q['shift_mm'],[60,150,220,280]))
    assert info['original']['gear']==2 and info['original']['service']==0
    assert info['answer']['gear']==5 and info['answer']['service']==.75
    r,=[x for x in info['probes']if 'gap_mm'in x]
    assert all(r[k]==v for k,v in info['answer'].items())
    assert len(r['gap_mm'])==4 and len(r['z_mm'])==5 and min(r['gap_mm'])>24.5
    assert [round(b[0]-a[1],4) for a,b in zip(r['z_mm'],r['z_mm'][1:])]==r['gap_mm']
    print('MEASUREMENTS PASS 34 marks, 10 live settings, 4 clearances, website matches table')
if __name__=='__main__':
    inventory()
    views()
    figures()

from pathlib import Path
from itertools import product
import re,hashlib
p=Path(__file__).resolve().parents[3]/'Joint Experiments'/'20261219-r17-tree-buffer-history'
for row in (p/'EVIDENCE-SHA256').read_text().splitlines():
    h,name=row.split('  ')
    assert hashlib.sha256((p/name).read_bytes()).hexdigest()==h
def records(path):
    return [line[line.index('buffer-history '):] for line in path.read_text().splitlines() if 'buffer-history ' in line]
rows=records(p/'evidence/configured.log')
assert len(rows)==30 and rows==records(p/'evidence/rented.log')
print(len(rows),rows[0])
# g maps positive states to positive states, zero is ready, -1 retained
def run(g,W,start=None):
    s=len(g) if start is None else start
    ret=[]
    for letter in W:
        if s==-1:cnt=1
        elif letter=='F':
            cnt=0
            s=max(0,s-1)
        else:
            cnt=2
            s=-1 if not s else g[s-1]
        ret.append((cnt,s==-1))
    return ret
g0=(1,2)
g1=(2,2)
for j,lane in enumerate(('pooled-zero','pooled-one','pooled-two','no-freelist','small-only')):
    lane_rows='\n'.join(r for r in rows if f'lane={lane} ' in r)
    held,success=re.search('held_reads=(.) successful=(.*)',lane_rows).groups()
    acquired=tuple(map(int,re.search('restored_objects=(.),(.)',lane_rows).groups()))
    retained=int(re.search('phase=late-after-restore retained=(.)',lane_rows).group(1))
    before=int(re.search('phase=late-before-hold retained=(.)',lane_rows).group(1))
    assert before==1+(j>=3)
    assert int(held)==(j if j<3 else 1)
    for g in (g0,g1):
        if j<3:
            assert run(g,'S')==[(2,False)]
        out=run(g,'F'*int(held)+'SS',2 if j<3 else -1)
        assert (not int(held) or (out[0][0]!=0)==(success=='true'))
        assert tuple(v[0] for v in out[-2:])==acquired
        assert out[-2][1]==(retained==2)
    print(lane,held,success,acquired,retained)
ops=0
for mode in ('retention','counts'):
    for n in range(1,7):
        found=[]
        for word in product('FS',repeat=n):
            assert ops<256
            ops+=1
            def see(g):
                out=run(g,word)
                return out if mode=='retention' else [a for a,_ in out]
            if see(g0)!=see(g1):found.append((''.join(word),see(g0),see(g1)))
        if found:break
    assert n==(4 if mode=='retention' else 5)
    print(mode,found)
print(ops)

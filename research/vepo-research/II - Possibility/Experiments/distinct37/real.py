from pathlib import Path
from collections import defaultdict
from math import log2
import json,sys
base=Path(__file__).resolve().parent.parent
sys.path.append(str(base/'obligations11'))
from source import fetch,pins
from line_edits import compile_family
from menus import _Words
from itertools import product
work=direct=0
def charge(k):
    global work
    if work+k>2_000_000: raise OverflowError('steps')
    work+=k
def cases(menus,targets):
    global direct
    low=sum(min(map(len,c)) for c in menus)
    weights=[abs(len(c[0])-len(c[1])) for c in menus if len(c)==2]
    k=len(weights)
    if (sum(weights)+1)*(k+1)>8000000: raise OverflowError('packed')
    dp=1
    for v in weights:
        dp+=dp<<(v*(k+1))
    bylen=[(dp>>((v-low)*(k+1)))&((1<<(k+1))-1) for v in targets]
    machine=_Words(200000)
    s=0
    for site in reversed(menus):
        nxt=[machine.prepend(lines(c),s) for c in site]
        s=nxt[0] if len(nxt)==1 else machine.union(*nxt)
    charge(len(machine.nodes)+len(machine.cache))
    if machine.count[s]==1<<k: actual=bylen.copy()
    else:
        def at(L):
            pending=[(s,L)]
            done={}
            while pending:
                u,n=pending[-1]
                charge(1)
                final,arcs=machine.nodes[u]
                count=int(final and n==0)
                for a,v in arcs:
                    if len(a)>n: continue
                    key=v,n-len(a)
                    if key not in done:
                        pending.append(key)
                        break
                    count+=done[key]
                else:
                    if len(done)>=200000: raise OverflowError('pairs')
                    done[u,n]=count
                    pending.pop()
            return done[s,L]
        actual=[at(n) for n in targets]
    if k<=14:
        direct+=1<<k
        assert direct<=150000
        outputs=[b''.join(p) for p in product(*menus)]
        assert len(set(outputs))==machine.count[s]
        assert [sum(len(x)==n for x in outputs) for n in targets]==bylen
        assert [sum(len(x)==n for x in set(outputs)) for n in targets]==actual
    print(k,len(machine.nodes),len(machine.cache),machine.count[s],bylen,actual)
def lines(z):
    a=z.split(b'\n')
    return [x+b'\n' for x in a[:-1]]+([a[-1]] if a[-1] else [])
idx=json.loads((base/'obligations11'/'sources.json').read_bytes())
old,new=(fetch(idx,sys.argv[1],pins[i]) for i in (0,2))
family=compile_family(old,new)
counts=defaultdict(int)
menus=defaultdict(list)
for p,v,records in family.blocks:
    if v<=0: menus[p].append([b''.join(records)])
    else:
        menus[p][-1].append(b''.join(records))
        counts[p]+=1
size=0
for p in sorted(counts,key=lambda p:(-counts[p],p))[:8]:
    lengths=[len(x.get(p,b'')) for x in [old,new]]
    size+=sum(lengths)
    assert size<=8*1024**2
    print(p,lengths,counts[p])
    try: cases(menus[p],lengths)
    except OverflowError as e: print('abstain',e)
print('totals',size,work,direct)

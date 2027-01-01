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
work=28775
direct=0
def charge(k):
    global work
    if work+k>2_000_000: raise OverflowError('steps')
    work+=k
def cases(menus,targets):
    global direct
    low=sum(min(map(len,c)) for c in menus)
    weights=[abs(len(c[0])-len(c[1])) for c in menus if len(c)==2]
    k=len(weights)
    B=min(targets)-low
    assert max(targets)-low==sum(weights)-B
    eligible=sorted(w for w in weights if w<=B)
    print('cost',len(eligible),sum(weights),B,k)
    def part(w):
        lane=len(w)+1
        width=lane*(B+1)
        if width>8000000: return None
        mask=(1<<width)-1
        data=1
        for u in w:
            data+=((data&((1<<(width-u*lane))-1))<<(u*lane))
        return lane,data
    left=part(eligible[::2])
    right=part(eligible[1::2])
    bylen=None
    if left and right:
        charge(B+1)
        a,x=left
        b,y=right
        def digits(x,lane):
            raw=x.to_bytes((x.bit_length()+7)//8,'little')
            for j in range(B+1):
                pos=j*lane
                yield (int.from_bytes(raw[pos//8:(pos+lane+7)//8],'little')>>(pos%8))&((1<<lane)-1)
        val=sum(i*j for i,j in zip(digits(x,a),reversed(list(digits(y,b)))))
        bylen=[val,val]
    else: print('abstain split')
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
for p in sorted(counts,key=lambda p:(-counts[p],p))[:2]:
    lengths=[len(x.get(p,b'')) for x in [old,new]]
    size+=sum(lengths)
    assert size<=8*1024**2
    print(p,lengths,counts[p])
    try: cases(menus[p],lengths)
    except OverflowError as e: print('abstain',e)
print('totals',size,work,direct)

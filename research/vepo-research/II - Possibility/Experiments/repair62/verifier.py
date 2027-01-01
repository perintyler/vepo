from pathlib import Path
import json,math,sys
from collections import Counter
def verify(game,public,Q,t):
    B,rows=game
    dom,boxes,costs,order=public
    keys=sorted(map(tuple,order))
    assert len(keys)==len(set(keys))==170
    extras={1<<i:k for i,k in enumerate(keys)}
    free=1<<170
    extras[free]=('crates/vepo-cli/tests/warm_target.rs',512)
    union=B.copy()
    for p,b in extras.values():
        assert b and not b&(b-1) and not b&union[p] and b&dom[p]
        union[p]|=b
    assert all(any(not union[p]&b for p,b in box) for box in boxes)
    assert set(union)==set(dom)
    for p,m in B.items(): assert m and not m&~dom[p] and not any(p==s and m&b for s,b in keys)
    w=Counter()
    def leaf(P,D,x):
        assert x>=0 and not x&~(P|free) and not P&D
        assert (P|D).bit_count()<=Q
        masks=B.copy()
        while x:
            b=x&-x
            p,k=extras[b]
            masks[p]|=k
            x-=b
        v=math.prod(m.bit_count() for m in masks.values())
        c=0
        for p,m in masks.items():
            top=0
            while m:
                b=m&-m
                top=max(top,costs[p][b.bit_length()-1])
                m-=b
            c+=top
        assert v>=10**12 and c<=12263
        w['max']=max(w['max'],(P|D).bit_count())
        w['min_volume']=min(w.get('min_volume',10**30),v)
        w['max_edits']=max(w['max_edits'],c)
        w['leaves']+=1
        w['f'+str(D.bit_count())]+=1
    def walk(node,P,D):
        if D.bit_count()==2:
            # all remaining keys are guaranteed passes but must still be requested
            leaf(P|node&~free,D,node)
            return
        path,x,children=node
        assert len(path)==len(children)
        for k,child in zip(path,children):
            assert k in extras and k!=free and not k&(P|D)
            walk(child,P,D|k)
            P|=k
        leaf(P,D,x)
    walk(t,0,0)
    assert w['leaves']<=1+Q+Q*(Q-1)//2
    print(Q,w)
if __name__=='__main__':
    root=Path(__file__).resolve().parent.parent/'minimax59'
    for s in sys.argv[1:]:
        verify(json.loads((root/'game.json').read_bytes()),json.loads((root/'public.json').read_bytes()),int(s),json.loads(Path('tree'+s+'.json').read_bytes()))

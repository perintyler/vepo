from pathlib import Path
import sys,json,random,itertools
base=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(base/'volume55'))
from menus import *
def project(d,boxes,costs,E,w):
    floors={}
    for p,m in d.items():
        for b in bits(m):
            x=costs[p][b.bit_length()-1]
            prices={**costs,p:[max(x,y) for y in costs[p]]}
            rect=tuple(tuple((s,v) for s,v in box if s!=p) if dict(box).get(p,0)&b else box for box in boxes)
            stat=Counter()
            front=volume(d,rect,prices,stat)
            w.update(stat)
            w['calls']+=1
            assert w['visits']<=2000000 and w['pairs']<=7000000
            if front: assert front[0][0]+32>=E
            c,v,y=max([r for r in front if r[0]<=E],default=(None,0,None))
            if y: assert y[p]&b and price(y,costs)==c and size(y)==v and valid(y,boxes)
            floors[p,b]=v
    return floors

def tiny():
    r=random.Random(6301)
    w=Counter()
    for trial in range(64):
        d={i:(1<<r.randint(1,3))-1 for i in range(r.randint(1,4))}
        boxes=tuple(tuple((p,r.randint(1,d[p])) for p in sorted(r.sample(list(d),r.randint(1,len(d))))) for j in range(r.randint(0,6)))
        costs={p:[r.randint(-1,5) for _ in bits(m)] for p,m in d.items()}
        E=r.randint(0,15)
        result=project(d,boxes,costs,E,w)
        best=dict.fromkeys(result,0)
        for ms in itertools.product(*(range(1,m+1) for m in d.values())):
            w['masks']+=1
            assert w['masks']<=10**5
            selected=dict(enumerate(ms))
            if valid(selected,boxes) and price(selected,costs)<=E:
                v=size(selected)
                for p,m in selected.items():
                    for b in bits(m): best[p,b]=max(best[p,b],v)
        assert result==best
    print('tiny',w)
if __name__=='__main__':
    tiny()
    d,raw,costs,keys=json.loads((base/'minimax59/public.json').read_bytes())
    boxes=tuple(tuple(map(tuple,b)) for b in raw)
    paid={p:0 for p in d}
    for p,b in keys: paid[p]|=b
    B,rows=json.loads((base/'minimax59/game.json').read_bytes())
    w=Counter()
    try: result=project(d,boxes,costs,12263,w)
    finally: print('real',w)
    for V in (1,10**12):
        reduced={p:sum(b for b in bits(m) if result[p,b]>=V) for p,m in d.items()}
        remain=[box for box in boxes if all(reduced[p]&v for p,v in box)]
        print('threshold',V,'values',sum(m.bit_count() for m in reduced.values()),'paid',sum((paid[p]&m).bit_count() for p,m in reduced.items()),'remain',len(remain),remain[:3])
        print('above B',[(p,m&~(B[p]|paid[p])) for p,m in reduced.items() if m&~(B[p]|paid[p])])
        assert all(B[p]&~m==0 for p,m in reduced.items())
    print('retained',json.dumps(reduced,sort_keys=True))
    print('per option',json.dumps([(p,b,v) for (p,b),v in result.items()]))

from protect374 import *
from leave375 import control
from gate364 import units
from source_ordinal import TREE,min_fill
from hashlib import sha256
from pathlib import Path
def evidence():
    base=Path(__file__).parent.parent/'detour363'
    assert sha256((base/'EVIDENCE.sha256').read_bytes()).hexdigest()=='4fa9490fe07d3185a7407981f68a4703ec23e8fb4c9aa66fa74b4f5ba41e48f1'
    assert sha256((base/'detour.py').read_bytes()).hexdigest()=='73428c1aacc04feb3f2ee07b5715b11871988e87185f12159f260fdc89cda86f'
    assert sha256((base/'native.log').read_bytes()).hexdigest()=='4c178ca04d940e48b1aec57468b74e5120b41a1afeb3cfe7a31ad206dc90a43c'
def parts(rep,R,w):
    def step(row):
        F={rep[EARLY],-rep[LATE]}|{rep[i] if i>0 else -rep[-i] for i in row}
        if any(-x in F for x in F):return
        U=units(R,F,w)
        if U is None:return
        if row in TREE:
            x=TREE[row]
            if -rep[x]not in U:yield from step(row+(x,))
            if rep[x]not in U:yield from step(row+(-x,))
        else:
            C=[tuple(x for x in c if -x not in U)for c in R if not U.intersection(c)]
            G={v:set()for v in set(rep.values())-set(map(abs,U))}
            for c in C:
                assert len(c)>1
                S=set(map(abs,c))
                for v in S:G[v].update(S-{v})
            order,width=min_fill(G,w)
            yield row,U,C,order,max(width)
    yield from step(())
def run():
    evidence();M=control()
    P=classify();V,C,rep,R,L=data()
    assert all(rep[v]==v for v in P)
    w=Work();cost=Work();missing=[];counts=Counter()
    for j,(row,F,C,O,t)in enumerate(parts(rep,R,w)):
        print("path",j,row,len(F),len(C),t,flush=True)
        m=attempt(O,C,set(P)&set(O),cost)
        if m is None:
            missing.append(j);continue
        for S,n in m.items():
            code=sum(1<<k for k,v in enumerate(P)if v in S|F)
            counts[code]+=n
        print("mass",j,len(m),sum(m.values()).bit_length(),flush=True)
    print('work',w,cost,'missing',missing)
    if missing:return
    extra=sum(counts.values());N=sum(M.values())
    Z=Counter(M)+counts
    print('total',extra+N)
    print('extra',extra)
    print('ratio',extra/N,'share',extra/(extra+N))
    print('width2',1-sum(v*v for v in Z.values())/(extra+N)**2)
    print('added',json.dumps(counts,sort_keys=True))
if __name__=='__main__':run()

from guards import *
from git_replay import TIP,snapshot
from twophase import optimize
from eight import compile_parallel
items=sorted(snapshot(TIP))
tmp=Leaf(7,b'tmp')
for r,m in ((2,200),(10,40),(20,20),(40,40)):
    roots=tuple(f'r{i:03}'.encode() for i in range(r))
    xs=[[p+b'/in/'+q for q in items[:m]] for p in roots]
    ys=[[p+b'/out/'+q for q in items[:m]] for p in roots]
    for opt in (0,1):
        slots=[p+s for p in roots for s in (b'/0',b'/1')] if opt else []
        ins=tuple(sorted([(p,P) for row in xs for p in row for P in [Guard.PRESENT]]+[(p,Guard.ANY) for p in slots]))
        out=tuple(sorted((q,Original(p)) for i,row in enumerate(xs) for p,q in zip(row,ys[(i+1)%r])))
        z=Plan(roots,ins,out)
        w=optimize(z)
        serial=[put(p,tmp) for p in slots]+[delete(p,tmp) for p in slots]
        def probe(p):
            serial.extend([put(p,tmp,Guard.ABSENT),delete(p,tmp)])
        def transfer(x,y):
            serial.extend(move(p,q) for p,q in zip(x,y))
        one=[roots[0]+b'/park/'+q for q in items[:m]]
        two=[roots[-1]+b'/park/'+q for q in items[:m]]
        transfer(xs[-1],one)
        probe(roots[-1])
        for i in range(r-2,-1,-1):
            transfer(xs[i],ys[i+1])
            if i==0:transfer(one,two)
            probe(roots[i])
        transfer(two,ys[0])
        assert compile_edits(serial)==z
        assert len(serial)==r*m+2*m+(2+4*opt)*r
        print(TIP,r,m,opt,2*r*m-r,len(serial),w.work,w.depth,flush=True)
z=Plan((b'a',b'b'),tuple((b'a/'+p,Guard.PRESENT) for p in items),tuple((b'b/'+p,Original(b'a/'+p)) for p in items))
print('one-way',compile_parallel(z).work,optimize(z).work,optimize(z).depth)

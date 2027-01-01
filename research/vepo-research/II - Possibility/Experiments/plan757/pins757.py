from plan757 import *
from order_blocks import Work
for key,args in cases():
    if key not in [((8,0),0),((16,0),5)]:continue
    ix=Nearest(*args)
    i=min(ix.select(0,Work())[0]^ix.select(ix.count-1,Work())[0])
    for k in ([4] if key[0]==(8,0) else [2,4]):
        line=next(s for s in (Path(__file__).parent/"scope.log").read_text().splitlines() if s.startswith("ok "+str(key)+" "+str(k)+" "))
        expected=ast.literal_eval(line.split(" "+str(k)+" (")[1].split(")")[0])
        sides=[]
        for positive in [True,False]:
            gc.collect()
            memory()
            w=Budget()
            try:
                t=solve(args,w,k,yes={i} if positive else set(),no=set() if positive else {i})
                print("pin",key,k,i,positive,t,w["dd_nodes"])
                sides.append(t)
            except (OverflowError,RecursionError) as e:print("unknown",key,k,i,positive,str(e))
        if len(sides)==2:
            assert tuple(map(sum,zip(*sides)))==expected and all(t[0] for t in sides)
            print("match",key,k)

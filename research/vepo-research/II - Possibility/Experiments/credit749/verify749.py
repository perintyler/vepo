from order_blocks import Work
from credit749 import *
targets={'greedy':(121734491453521920,5602840113689300828160),((8,0),0):(35,613063)}
for key,args in cases():
    if key not in targets:continue
    ix=Nearest(*args)
    i=min(ix.select(0,Work())[0]^ix.select(ix.count-1,Work())[0])
    rows=[]
    for side in (True,False):
        w=Budget()
        try:
            answer=solve(args,w,True,{i} if side else set(),set() if side else {i})
            rows.append(answer)
            print("pin",key,i,side,answer,w['dd_nodes'])
        except (OverflowError,RecursionError) as e:
            print("abstain",key,i,side,str(e))
    if len(rows)==2:
        assert tuple(map(sum,zip(*rows)))==targets[key] and min(map(min,rows))>0
        print("equal",key)

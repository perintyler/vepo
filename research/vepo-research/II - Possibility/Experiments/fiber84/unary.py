from check import *
def categorize(group,cell):
    single=defaultdict(list)
    many=[]
    total=0
    for root,w in group.items():
        if not finer(root,P):continue
        scope=[i for i,(col,m) in enumerate(zip(root,cell)) if sum(bool(x&m) for x in col)>1]
        if len(scope)==1:single[scope[0]].append((root[scope[0]],w))
        if len(scope)>1:many.append((scope,w))
        if len(scope)>0:total+=w
    return single,many,total
def loss(clauses,x,y):
    return sum(m for r,m in clauses if all(not x&s or not y&s for s in r))
def bounds(group,cell):
    single,many,total=categorize(group,cell)
    vals=[]
    for i,v in single.items():
        scores={x:max(loss(v,x,y) for y in bits(cell[i])) for x in bits(cell[i])}
        vals.append((i,min(scores.values()),[x for x,n in scores.items() if n==min(scores.values())]))
    return total,vals,many,sum(w for _,w,_ in vals)+sum(w for _,w in many)
if __name__=='__main__':
    cell=tuple(max(row,key=int.bit_count) for row in P)
    print(cell)
    for group in (lo,hi):
        print(bounds(group,cell))

"""Use only histograms from the archived oracle interface. Output 96 histograms."""
from itertools import product
from functools import lru_cache
from collections import defaultdict

colors = ((1,0),(0,1),(0,0))
ends = list(product(colors,repeat=2))
def minus(x,y):
    return (x[0]-y[0],x[1]-y[1])
def change(row,op):
    i,j,sign = op
    return tuple(x+sign*y for x,y in zip(row[i],row[j]))
ops = [(i,i,0) for i in range(4)] + [(i,j,s) for i in (0,1) for j in (2,3) for s in (1,-1)]

@lru_cache(None)
def build(states,left):
    if len(states)==1:
        return next(iter(states))
    if not left:
        return None
    for op in ops:
        split = defaultdict(list)
        for row in states:
            split[change(row,op)].append(row)
        if len(split)<2:
            continue
        children = {}
        for response, group in split.items():
            branch = build(tuple(group),left-1)
            if branch is None:
                break
            children[response] = branch
        else:
            return (op,children)
    return None

def recover(oracle):
    anchors = {(h,p,c,r):oracle((h,p,c,r,p,r))[:2]
               for h,p,c,r in product(range(3),range(2),range(2),range(2))}
    def probe(op):
        i,j,s = op
        h = i if i<2 else 0
        c = j-2 if j>=2 else 0
        p,r = 0,int(s<0)
        response = oracle((h,p,c,r,int(i<2),int(j>=2 and s>=0)))[:2]
        return minus(response,anchors[h,p,c,r])
    states = set()
    for candidate in product(ends,repeat=4):
        if all(minus(minus(obs,candidate[h][p]),candidate[2+c][r]) in colors
               for (h,p,c,r),obs in anchors.items() if h<2):
            states.add(tuple(minus(y,x) for x,y in candidate))
    tree = build(tuple(sorted(states)),3)
    assert tree is not None
    count = 0
    while len(tree)==2:
        op,branches = tree
        tree = branches[probe(op)]
        count += 1
    alpha = tree[:2] + (minus(oracle((2,0,0,0,1,0))[:2],anchors[2,0,0,0]),)
    beta = tree[2:]
    predictions = {}
    for key,obs in anchors.items():
        h,p,c,r = key
        for a,t in product(range(2),repeat=2):
            i,j = (x+(a-p)*v+(t-r)*w for x,v,w in zip(obs,alpha[h],beta[c]))
            predictions[key+(a,t)] = (i,j,3-i-j)
    return predictions, len(states), count+25

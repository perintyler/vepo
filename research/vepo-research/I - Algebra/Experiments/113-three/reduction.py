from itertools import groupby, product
from operator import itemgetter
from three import compile_menu

def linearize(triples,q):
    out=[]
    for i,(x,y,z) in enumerate(triples):
        a,b=q+2*i,q+2*i+1
        out.extend([(x,a,a),(a,y,b),(b,b,z),(a,b,a),(b,a,b)])
    return out

def tests(triples):
    out=[]
    for axis in range(3):
        sides=[]; bridges=[]
        for _,row in groupby(sorted(enumerate(triples),key=lambda t:t[1][axis]),lambda t:t[1][axis]):
            ids=[2*i for i,t in row]
            for a,b in zip(ids,ids[1:]):
                sides.extend([(a,b),(a+1,b+1)])
            bridges.append((ids[0],ids[0]+1))
        out.append((sides,sides+bridges))
    return out

def alias(triples):
    costs={'x':0,'y':0}
    masks=[]; p=[]; q=[]; left=[]; right=[]
    for bit,orders in zip([[],['x'],['y']],tests(triples)):
        for price,row in enumerate(orders):
            key=len(masks)
            masks.append(frozenset([key,*bit]))
            costs[key]=price
            p.append((key,0,len(row)))
            q.append((key,0,len(row)))
            left.extend(a for a,b in row)
            right.extend(b for a,b in row)
    return (p,q,masks,costs,['x','y']),left+right

def separate(triples):
    # One independent left and right occurrence per entry at each level.
    labels=[]; actions=[]
    for orders in tests(triples):
        layer=[]
        for row in orders:
            n=len(labels)
            labels.extend(x for e in row for x in e)
            layer.append([(i,i+1) for i in range(n,len(labels),2)])
        actions.append(layer)
    m=len(labels)
    lanes=[[],[]]
    for k in range(max(labels).bit_length()):
        start=len(labels)-m
        def bit(i):return labels[i]>>k&1
        for i in sorted(range(start,start+m),key=bit):
            lanes[bit(i)].append((i,len(labels)))
            labels.append(labels[i])
    for i in range(len(labels)-m,len(labels)):
        lanes[1].append((i,len(labels)))
        labels.append(labels[i])
    n=len(labels)
    lanes[0].extend((i,i+1) for i in range(n-m,n-1) if labels[i]==labels[i+1])
    wiring=[[(i,i) for i in range(n)],*lanes]
    costs=dict.fromkeys([*range(2*n),'x','y'],0)
    masks=[]
    for group,layer in zip([[],['x'],['y']],actions):
        for price,row in enumerate(wiring+layer):
            assert all(a<c and b<d for (a,b),(c,d) in zip(row,row[1:]))
            key='cost'+str(price)
            costs[key]=price
            masks.append(frozenset([*group,key,*(a for a,b in row),*(b+n for a,b in row)]))
    p=[(i,0,1) for i in range(n)]
    q=[(i,0,1) for i in range(n,2*n)]
    return (p,q,masks,costs,['x','y']),labels*2

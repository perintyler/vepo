"""Build finite panels of separating queries, including a necessary proper filter."""
from itertools import product,combinations
from historyshape_probe_control import faces,emit,answer,observe
from walk_local_control import distances


def panel(where,graphs,B,ids,w):
    B=max(B,sum(w)+1)
    keys=[[] for _ in graphs]
    tests=[[] for _ in graphs]
    y=w[0]
    for a,b in product(ids,repeat=2):
        ext=[(B+i,a) for i in set(w)]
        raw=[b if i==y else B+i for i in w]
        for j,g in enumerate(graphs):
            keys[j].append(b in distances(g,a))
            tests[j].append(b not in observe(g+ext,raw)[0])
            assert keys[j][-1]==tests[j][-1]
    trials=[]
    for v in faces(w):
        for values in product(ids,repeat=len(set(v))):
            f=[0]*(max(w)+1)
            for i,x in zip(sorted(set(v)),values,strict=True):
                f[i]=x
            word=[f[x] for x in v]
            data=set()
            for j,g in enumerate(graphs):
                r=answer(g,word)
                keys[j].append(r)
                if r is None:
                    continue
                k,c=r
                d=tuple(distances(g,f[i])[c] if i in v else 0 for i in range(len(f)))
                data.add((k,d))
            for k,d in sorted(data):
                trials.append((w,v,f,list(d),B,k))
    packets=[]
    for i in range(0,len(trials),24):
        packets.extend(emit(where,trials[i:i+24]))
    for (_,v,f,_,_,k),(ext,raw,chosen) in zip(trials,packets,strict=True):
        for j,g in enumerate(graphs):
            old=answer(g,[f[x] for x in v])
            expected=B if old is None or old[0]>k else old[1]
            c=answer(g+ext,chosen)[1]
            assert c==expected
            tests[j].append(c)
    for x,y in combinations(range(len(graphs)),2):
        assert (keys[x]==keys[y])==(tests[x]==tests[y])
    print(w,len(trials),"thresholds on",len(graphs),"graphs",len(set(map(tuple,keys))),"classes")


def example(t):
    # Private unit paths realize costs to x=0, y=1 and z=2.
    es=[]
    next_id=5
    for i,ds in [(3,[1,9,t]),(4,[9,1,5])]:
        for j,n in enumerate(ds):
            route=[i]+list(range(next_id,next_id+n-1))+[j]
            es.extend(zip(route,route[1:]))
            next_id+=n-1
    return es


def run(where,build=False):
    edges=[(x,y) for x in range(4) for y in range(x)]
    graphs=[[e for j,e in enumerate(edges) if i>>j&1] for i in range(64)]
    w=[1,2,0,1,2,2,2]
    panel(where,graphs,4,[2,3],w)
    left,right=example(4),example(5)
    for v in [w,[1,2,0],[0,0,1]]:
        for f in product([3,4],repeat=len(set(v))):
            q=[f[i] for i in v]
            assert answer(left,q)==answer(right,q)
    assert answer(left,[3,4])==(9,2) and answer(right,[3,4])==(10,0)
    trial=(w,[1,0],[4,3,0],[5,4,0],40,9)
    (ext,raw,chosen),=emit(where,[trial])
    assert observe(left+ext,raw)==(chosen,None,(11,2))
    assert observe(right+ext,raw)==(chosen,None,(11,40))
    print("all raw and all three-survivor scores agree, proper two-class filter essential")

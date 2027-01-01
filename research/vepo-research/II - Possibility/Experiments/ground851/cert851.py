from main850 import cases,json,Path
from repair_rules import valid,labels
E=Path(__file__).parent
def read(n):return list(map(json.loads,(E.parent/n).read_text().splitlines()))
def transfer(args,y,z):
    x,B,F,D,K=args
    V=set(x)
    assert all(set(ids)<=V for ids in z['bits'])
    A,C,L,R=[{i:i in ids for i in V} for ids in z['bits']]
    obs={i:q for i,(_,q,v) in enumerate(K)}
    assert valid(A,B) and valid(C,B) and valid(L,B) and valid(R,B)
    assert labels(A,obs)==labels(x,obs) and labels(C,obs)==labels(y,obs)
    assert labels(L,obs)==labels(R,obs)
    costs=[sum(a[i]!=b[i] for i in V) for a,b in [(A,L),(C,R)]]
    assert z['pair']==costs and max(costs)==z['radius']
    return [sum(not valid(s,[r]) for r in F) for s in [L,R]]
if __name__=='__main__':
    data=read('runs850/main.log')
    by={(k,j):a for k,j,a in cases()}
    for r in data:
        k=r['key']
        if r['tag']=='base':
            for mode in ['visible','physical']:
                z=r[mode]
                print(k,mode,z['radius'],transfer(by[k,0],by[k,1][0],z))

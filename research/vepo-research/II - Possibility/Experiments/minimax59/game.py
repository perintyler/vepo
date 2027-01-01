from collections import Counter
import json
def solve(rows,Q,E,F,w):
    # Exact fixed order game. A batch pays for k queries, keeps every pass.
    stride=Q+1
    slab=(E+1)*stride
    n=slab*(F+1)
    assert n*len(rows)<=200000 and n*2<=50000
    nextrow=[1]*n
    policy=[]
    for path,free,ops in reversed(rows):
        row=[0]*n
        actions=bytearray(n)
        for f in range(F+1):
            for e in range(E+1):
                start=f*slab+e*stride
                for q in range(Q+1):
                    idx=start+q
                    best=free*nextrow[idx]
                    bestk=0
                    for k,(cost,key) in enumerate(ops,1):
                        if cost>e or k>q: break
                        a=idx-cost*stride-k
                        value=(free+k)*nextrow[a]
                        w['candidates']+=1
                        for j in range(1,min(k,f)+1):
                            w['candidates']+=1
                            pos=a-j*slab+(cost*stride if j==k else 0)
                            value=min(value,(free+k-j)*nextrow[pos])
                        if value>best: best,bestk=value,k
                    row[idx]=best
                    actions[idx]=bestk
        policy.append(actions)
        nextrow=row
        w['states']+=n
        assert w['candidates']<=8000000
    return nextrow,policy[::-1],slab,stride

def sorters():
    return [lambda r: (-sum(c==1 for c,k in r[2])/r[1],-sum(c<=2 for c,k in r[2])/r[1],r[0]),
            lambda r: (sum(c==1 for c,k in r[2])/r[1],sum(c<=2 for c,k in r[2])/r[1],r[0]),
            lambda r: (r[1],-sum(c==1 for c,k in r[2]),-sum(c<=2 for c,k in r[2]),r[0]),
            lambda r: (r[1],sum(c==1 for c,k in r[2])==0,sum(c==1 for c,k in r[2]),-len(r[2]),r[0])]

if __name__=='__main__':
    B,rows=json.load(open('game.json'))
    for i,fn in enumerate(sorters()):
        w=Counter()
        values,policy,slab,stride=solve(sorted(rows,key=fn),86,20,2,w)
        print(i,w,flush=True)
        for f in range(3):
            offset=f*slab+20*stride
            print(f,next((q for q in range(87) if values[offset+q]>=10**12),None),values[offset+74:offset+87],flush=True)

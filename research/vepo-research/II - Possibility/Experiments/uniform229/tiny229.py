from uniform229 import *
rng=Random(229)
w=Work()
for it in range(64):
    d=rng.randrange(2,7)
    s=[rng.randrange(1,4)for _ in range(d)]
    g=Groups(list(range(d)),[(-j-1,i+1)for j in range(1,d)for i in range(j)if i==0 or rng.randrange(3)==0])
    A=[[rng.randrange(-80,41)]+[rng.randrange(2)*40 for i in range(1,d)]for _ in range(rng.randrange(1,7))]
    I=[x for x in range(1<<d)if all(not g.pred[b]&~x for b in bits(x))]
    M=set(unions({leaves(g,s,g.universe,1,r):1 for r in A},w))
    def solve(S):
        D=dict.fromkeys(S,0)
        for r in A:
            w.charge('dp',len(S)**2)
            D={y:sum(r[i]for i in range(d)if y>>i&1)+max(c-changes(s,x,y) for x,c in D.items()) for y in S}
        return max(D.values())
    v,p=cut(g,s,A,1,Flow())
    assert solve(M)==v==solve(I)
print('tiny',64,w)
for line in (Path(__file__).parent/'main.log').read_text().splitlines():
    if line.startswith('graph'):
        _,t,raw=line.split(' ',2)
        F,H,a,M,missing=json.loads(raw)
        print(t,'full',str(F)in M,'empty',str(0)in M,'hub',str(H)in M)

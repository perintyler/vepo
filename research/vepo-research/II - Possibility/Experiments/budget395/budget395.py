from cuts395 import *
def solve(V,R,H,weights,a,b,k,d,G):
    assert valid(a,R)and valid(b,R)and d>=2 and k>=0
    n=max(V)+1
    def val(j,v):
        if j in (0,d):return 'true' if v in (b if j else a)else 'false'
        return f'x{j*n+v}'
    def lit(j,x):return val(j,x) if x>0 else inv(val(j,-x))
    with Solver()as s:
        for j in range(1,d):
            rows=[f'(declare-const {val(j,v)} Bool)'for v in V]
            rows.extend('(assert '+either(lit(j,x)for x in c)+')' for c in R)
            s.add('\n'.join(rows))
        for j in range(d):
            s.add('\n'.join('(assert '+either(f'(= {val(j,i)} {val(j+1,i)})'for i in sorted(edge))+')'for edge in H))
        costs=[];payments={}
        for v in V:
            if v in a^b:continue
            change=either(lit(j,-v if v in a else v)for j in range(1,d))
            payments[v]=change
            costs.extend([change]*weights[v])
        for group in G:
            s.add('(assert '+either(payments[v]for v in sorted(group)if v in payments)+')')
        if costs and k<len(costs):
            s.add('(assert ((_ at-most '+str(k)+') '+' '.join(costs)+'))')
        status=s.check()
        print("check",len(V),k,d,status,s.used,s.size,flush=True)
        if status!='sat':return status,None
        chain=[a]
        for j in range(1,d):
            X,_=s.values([j*n+v for v in V],set())
            z={i-j*n for i in X}
            assert z<=set(V)and valid(z,R)
            chain.append(z)
        chain.append(b)
        assert all(not any(h<=x^y for h in H)for x,y in zip(chain,chain[1:]))
        paid=set().union(*(z^a for z in chain))-(a^b)
        assert sum(weights[v]for v in paid)<=k
        print('verified',sorted(paid),[len(x^y)for x,y in zip(chain,chain[1:])])
        return status,chain
def run(V,R,H,W,a,b,k,tight,d=23):
    w=Work()
    G=required(R,H,a,b,w)
    bound,used=pack(G,W)
    if tight and k<bound:
        print('ruled out',k,bound);return 'unsat',None
    if tight and k==bound:
        active=(a^b)|used
        fixed={i if i in a else -i for i in V if i not in active}
        S=[tuple(x for x in c if -x not in fixed)for c in R if not fixed.intersection(c)]
        status,P=solve(sorted(active),S,[h for h in H if h<=active],W,a&active,b&active,k,d,G)
        if P:
            P=[s|(a-active)for s in P]
    else:status,P=solve(V,R,H,W,a,b,k,d,G)
    if P:
        assert P[0]==a and P[-1]==b and all(valid(x,R)for x in P)
        assert all(not any(h<=x^y for h in H)for x,y in zip(P,P[1:]))
        paid=set().union(*(s^a for s in P))-(a^b)
        assert sum(W[v]for v in paid)<=k
    return status,P
if __name__=='__main__':
    for tight in (False,True):
        print('saturate',tight)
        for *row,k in cases():
            for t in (k,k-1):run(*row,t,tight)

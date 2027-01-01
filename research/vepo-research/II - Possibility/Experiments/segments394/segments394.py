from isolate339 import both,either,inv,Solver
from proof384 import targets,Work,data
from detour_bounds import WITNESSES,decode
from routing_domains import PAIRS,valid
from collections import Counter
import json,re
def cases():
    V,C,rep,R,L=data()
    H=targets()
    for file,j,k in [(WITNESSES,-1,7),(PAIRS,0,2)]:
        raw=json.loads(file.read_bytes())[j]
        x,y=(decode(s,rep)for s in raw)
        a,b=({rep[i]for i in state}for state in (x,y))
        assert valid(x,C)and valid(y,C)and valid(a,R)and valid(b,R)
        yield sorted(L),R,H,Counter(rep.values()),a,b,k
def solve(V,R,H,weights,a,b,k,d):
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
        costs=[]
        for v in V:
            if v in a^b:continue
            change=either(lit(j,-v if v in a else v)for j in range(1,d))
            costs.extend([change]*weights[v])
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
if __name__=='__main__':
    for *row,k in cases():
        for t in [k,k-1]:
            solve(*row,t,23)

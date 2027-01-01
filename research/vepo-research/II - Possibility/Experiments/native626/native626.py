from rank614 import inputs,queries
from engine568 import EXE,lit,Path,sha256,subprocess,re,TRUE

def check(tag,V,C,D,weights,on,off,best,strict=False,expected=None):
    lines=[f'(declare-const x{i} Bool)' for i in sorted(V)]
    lines+=['(assert (or '+' '.join(map(lit,c))+'))' for c in C]
    for j,(a,b) in D.items():
        lines.extend([f'(declare-const y{j} Bool)',f'(assert (= y{j} (and {lit(a)} {lit(b)})))'])
    lines.extend(f'(assert y{j})' for j in sorted(on))
    lines.extend(f'(assert (not y{j}))' for j in sorted(off))
    coeff=[];terms=[]
    for j,g in weights.items():
        if g:
            body=f'y{j}' if g>0 else f'(not y{j})'
            coeff.append(str(abs(g)))
            terms.append(body)
            if not strict:lines.append(f'(assert-soft {body} :weight {abs(g)})')
    if strict:
        lower=best+1-sum(min(v,0) for v in weights.values())
        lines.append('(assert ((_ pbge '+str(lower)+' '+' '.join(coeff)+') '+' '.join(terms)+'))')
    lines.append('(check-sat)')
    if not strict and best is not None:lines.append('(get-value ('+' '.join('x'+str(i) for i in sorted(V))+'))')
    lines.append('(get-info :all-statistics)')
    src=('\n'.join(lines)+'\n').encode()
    assert len(src)<8*1024**2
    p=subprocess.run([EXE,'-in','-smt2','rlimit=1000000','memory_max_size=320'],input=src,capture_output=True)
    assert len(p.stdout)+len(p.stderr)<8*1024**2
    s=p.stdout.decode()
    status=s.splitlines()[0]
    cost=int(re.findall(r':rlimit-count\s+(\d+)',s)[-1])
    print(tag,strict,status,cost,sha256(src).hexdigest(),len(src))
    assert cost<=8000000 and status in ('sat','unsat','unknown')
    if best is None or strict:
        if expected:assert status==expected
        else:assert status!='sat'
        return
    assert status!='unsat'
    x={int(i):b=='true' for i,b in re.findall(r'\(x(\d+) (true|false)\)',s)}
    if not x:
        assert status=='unknown'
        return
    def holds(t):return (abs(t)==TRUE or x[abs(t)])==(t>0)
    assert set(x)==set(V) and all(any(holds(t) for t in c) for c in C)
    S={j for j in D if all(holds(t) for t in D[j])}
    assert set(on)<=S and S.isdisjoint(off)
    value=sum(weights.get(j,0) for j in S)
    print("value",value,best)
    assert value<=best and (status!='sat' or value==best)
    return x,value

from run625 import *
from itertools import product
def check_small():
    for k,bits in enumerate(product([False,True],repeat=2)):
        V=[1,2]
        C=[(i if b else -i,) for i,b in zip(V,bits)]
        D={0:(1,TRUE),1:(2,TRUE),2:(1,-2)}
        u=(1<<1301)+151
        W={0:u,1:-5*u,2:3*u}
        a,b=bits
        target=u*a-5*u*b+3*u*(a and not b)
        for diff,status in [(0,'sat'),(1,'unsat')]:
            if target+diff-sum(min(v,0) for v in W.values())>0:
                check('tiny'+str(k),V,C,D,W,[],[],target+diff-1,True,status)

def controls():
    inv,K,laws,signed=instance621()
    p=inv.problem
    n=p.a.total
    base=sum(b*v for _,_,_,_,b,v in K)
    D={i:(r,g) for i,(_,_,r,g,_,_) in enumerate(K)}
    W={i:n*signed.get(i,0)+b*(2*v-n) for i,(_,_,_,_,b,v) in enumerate(K)}
    V=p.a.source
    row=next(r for r in Path(__file__).with_name('..').joinpath('reduce625','arc.log').read_text().splitlines() if r.startswith('model mixed 24 ')).split()
    obj=Fraction(row[4])
    assert (obj*n).denominator==1
    best=base-int(obj*n)
    z=int(row[5],16)
    x={i:bool(z>>i&1) for i in V}
    def evaluate(x):
        assert all(satisfies(c,x) for c in inv.clauses)
        mask=labels(K,x)
        assert all(not mask[r[0]] or any(all(mask[i] for i in t) for t in S) for r,S in laws.items())
        return sum(W[i] for i,b in enumerate(mask) if b)
    assert evaluate(x)==best
    return inv,K,D,W,best,x,evaluate,n
def compare():
    check_small()
    inv,K,D,W,best,x,evaluate,n=controls()
    V=inv.problem.a.source
    C=inv.clauses
    fixed=C+[(j if x[j] else -j,) for j in sorted(V)]
    for diff,status in [(0,'sat'),(1,'unsat')]:
        check('pin',V,fixed,D,W,[],[],best+diff-1,True,status)
    for mode in ['direct','reduced']:
        history=[]
        bias=0
        if mode=='reduced':
            V,C,F,history=simplify(V,C,list(D.values()),list(W.values()),Work())
            terms=sorted(t for t in F if t)
            D={j:t if len(t)==2 else (t[0],TRUE) for j,t in enumerate(terms)}
            W={j:F[t] for j,t in enumerate(terms)}
            bias=F[()]
        for strict in (False,True):
            result=check(mode,V,C,D,W,[],[],best-bias,strict)
            if result:
                y,v=result
                y[TRUE]=True
                for M in reversed(history):
                    y.update({j:y[abs(s)]==(s>0) for j,s in M.items()})
                del y[TRUE]
                assert evaluate(y)==v+bias
                print('incumbent',mode,(best-bias-v)/n)
if __name__=='__main__':compare()

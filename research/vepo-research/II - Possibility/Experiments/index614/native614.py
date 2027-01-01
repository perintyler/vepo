from rank614 import inputs,queries
from engine568 import EXE,lit,Path,sha256,subprocess,re,TRUE

def check(tag,V,C,D,weights,on,off,best,strict=False):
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
        assert status!='sat'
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
    print('value',value,best)
    assert value<=best and (status!='sat' or value==best)

if __name__=='__main__':
    V,C,D,L,N=inputs()
    scores={t[1]:int(t[2]) if t[2]!='None' else None for t in map(str.split,Path(__file__).with_name('rank.log').read_text().splitlines()) if t and t[0]=='case'}
    for tag,w,a,b in queries(D,L,N):
        if tag in {'size','minimum','trade','signed0','signed1','five'}:
            check(tag,V,C,D,w,a,b,scores[tag])
            if tag=='signed0':check(tag,V,C,D,w,a,b,scores[tag],True)

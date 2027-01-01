from hashlib import sha256
from pathlib import Path
import subprocess,re
from attached_rules import TRUE
from attached_inverse import satisfies
from donor_response import labels
EXE='/opt/homebrew/bin/z3'
assert sha256(Path(EXE).read_bytes()).hexdigest()=='c6a2d7cf5387b5c8352699952a3d9527351aeddc8df30284ab7fad0afde62a70'
def lit(i):
    if abs(i)==TRUE:return 'true' if i>0 else 'false'
    return 'x'+str(i) if i>0 else '(not x'+str(-i)+')'

def run(tag,V,C,F,N,target,limit,mode='opt',fixed=None):
    Z=[f'(declare-const x{i} Bool)' for i in sorted(V)]
    Z.extend('(assert (or '+' '.join(map(lit,row))+'))' for row in C)
    if fixed:
        Z.extend('(assert '+lit(i if fixed[i] else -i)+')' for i in sorted(fixed))
    weights=[]
    bits=[]
    prefs=[]
    for j,(_,_,r,g,b,v) in enumerate(F):
        name=f'a{j}'
        Z.append(f'(declare-const {name} Bool)')
        Z.append(f'(assert (= {name} (and {lit(r)} {lit(g)})))')
        weights.append(str(b))
        bits.append('(not '+name+')' if target[j] else name)
        if 2*v!=N:
            body=name if 2*v>N else '(not '+name+')'
            prefs.append(f'(assert-soft {body} :weight {b*abs(N-2*v)})')
    Z.append('(assert ((_ pble '+str(limit)+' '+' '.join(weights)+') '+' '.join(bits)+'))')
    if mode=='opt':Z.extend(prefs)
    Z.extend(['(check-sat)','(get-value ('+' '.join('x'+str(i) for i in sorted(V))+'))','(get-info :all-statistics)'])
    src=('\n'.join(Z)+'\n').encode()
    assert len(src)<8*1024**2
    p=subprocess.run([EXE,'-in','-smt2','rlimit=1000000','memory_max_size=320'],input=src,capture_output=True)
    assert len(p.stdout)+len(p.stderr)<8*1024**2
    s=p.stdout.decode()
    head=s.splitlines()[0] if s else 'empty'
    used=re.findall(r':rlimit-count\s+(\d+)',s)
    print(tag,sha256(src).hexdigest(),len(src),p.returncode,head,used,p.stderr[:80])
    if not used or int(used[-1])>8000000:raise OverflowError('resource')
    assert head in ('sat','unsat','unknown') and s.count('(error')<=int(head!='sat')
    if head=='unsat':return head,None
    x={int(i):b=='true' for i,b in re.findall(r'\(x(\d+) (true|false)\)',s)}
    if not x:
        assert head=='unknown'
        return head,None
    assert x.keys()==set(V) and all(satisfies(row,x) for row in C)
    if fixed:assert all(x[i]==v for i,v in fixed.items())
    present=labels(F,x)
    distance=sum(b for i,(*_,b,v) in enumerate(F) if present[i]!=target[i])
    score=sum(b*(N-v if present[i] else v) for i,(*_,b,v) in enumerate(F))
    print('model',distance,score/N)
    assert distance<=limit
    return head,(score,distance,x)

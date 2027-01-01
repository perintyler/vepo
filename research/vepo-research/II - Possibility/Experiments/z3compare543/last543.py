from proj542 import *
exe='/opt/homebrew/bin/z3'
assert sha256(Path(exe).read_bytes()).hexdigest()=='c6a2d7cf5387b5c8352699952a3d9527351aeddc8df30284ab7fad0afde62a70'

def lit(i):
    if abs(i)==TRUE:return 'true' if i>0 else 'false'
    return 'b'+str(i) if i>0 else '(not b'+str(-i)+')'

def constraints_smt(V,C):
    lines=[f'(declare-const b{i} Bool)' for i in sorted(V)]
    lines.extend('(assert (or '+' '.join(map(lit,c))+'))' for c in C)
    return lines

def z3(tag,V,C,extra,model=True):
    lines=constraints_smt(V,C)+extra+['(check-sat)']
    if model:lines.append('(get-value ('+' '.join(map(lit,sorted(V)))+'))')
    lines.append('(get-info :all-statistics)')
    src=('\n'.join(lines)+'\n').encode()
    assert len(src)<8*1024**2
    p=subprocess.run([exe,'-in','-smt2','rlimit=8000000','memory_max_size=384'],input=src,capture_output=True)
    text=p.stdout.decode()
    head=text.splitlines()[0] if text else 'empty'
    assert head in ['sat','unknown','unsat','empty'] or p.returncode!=0
    stats=re.findall(r':(rlimit-count|sat-decisions|decisions|conflicts|sat-conflicts)\s+(\d+)',text)
    print(tag,len(src),sha256(src).hexdigest(),p.returncode,head,stats,p.stderr.decode()[:150])
    if head!='sat' or not model:return head,None
    assert p.returncode==0 and '(error' not in text
    y={int(i):b=='true' for i,b in re.findall(r'\(b(\d+) (true|false)\)',text)}
    assert y.keys()==set(V) and all(satisfies(c,y) for c in C)
    return head,y

def soft(V):
    out=[]
    for t,w in V:
        if w:out.append(f'(assert-soft {t if w>0 else "(not "+t+")"} :weight {abs(w)})')
    return out

def controls():
    C=[(1,2),(-1,-2)]
    H=10**392
    for k in [1,-1]:
        _,y=z3('gap'+str(k),[1,2],C,soft([('b1',H),('b2',H+k)]))
        assert y[2]==(k==1)
    assert z3('infeasible',[1,2],C,['(assert (and b1 b2))'],False)[0]=='unsat'

def proof(M,C,terms,budget):
    terms=[(t if w>0 else '(not '+t+')',abs(w)) for t,w in terms if w]
    lines=['(set-option :produce-unsat-cores true)']+constraints_smt(M,C)
    for i,(t,w) in enumerate(terms):
        lines.extend([f'(declare-const s{i} Bool)',f'(assert (=> s{i} {t}))'])
    db=('\n'.join(lines)+'\n').encode()
    assert len(db)<8*1024**2
    print('proof',len(terms),len(db),sha256(db).hexdigest())
    p=subprocess.Popen([exe,'-in','-smt2','rlimit=8000000','memory_max_size=384'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    count=0
    seen=set()
    try:
        p.stdin.write(db)
        def visit(paid,B):
            nonlocal count
            if B<=0 or paid in seen:return
            assert count<256
            count+=1
            Q=' '.join('s'+str(i) for i in range(len(terms)) if i not in paid)
            p.stdin.write(f'(check-sat-assuming ({Q}))\n'.encode())
            p.stdin.flush()
            status=p.stdout.readline().strip()
            assert status==b'unsat',status
            p.stdin.write(b'(get-unsat-core)\n(get-info :all-statistics)\n(echo "done")\n')
            p.stdin.flush()
            line=p.stdout.readline()
            assert line.startswith(b'(')
            while b')' not in line:
                nextrow=p.stdout.readline()
                assert nextrow
                line+=nextrow
            core=sorted(int(t[1:]) for t in line.strip()[1:-1].split())
            assert core and all(i not in paid and 0<=i<len(terms) for i in core)
            stats=b''
            while True:
                row=p.stdout.readline()
                assert row
                if row.strip()==b'done':break
                stats+=row
            usage=int(re.search(rb':rlimit-count\s+(\d+)',stats)[1])
            assert usage<=8000000
            print('conflict',count,sorted(paid),core,usage)
            for i in core:visit(paid|{i},B-terms[i][1])
            seen.add(paid)
        visit(frozenset(),budget)
        print('certified',count)
    finally:
        p.stdin.close()
        p.wait(timeout=20)
        assert p.returncode==0

def main():
    controls()
    a=Attached(*map(read_snapshot,REFS))
    N,M,D,F=frequencies()
    C=[(-2006,2005)]+a.clauses
    E=reduce_cost(N,M,D,F)
    _,_,L=load()
    v,n,x=projected([C[0]]+constraints(L[1]),E,Work())
    assert objective(F,N,x)==v and all(satisfies(c,x) for c in C)
    print('target',v)
    def act(r,g):return '(and '+lit(r)+' '+lit(g)+')'
    terms=[(act(r,g),b*(2*k-N)) for p,t,r,g,b,k in F]
    _,y=z3('direct',M,C,soft(terms))
    if y:print('direct_gap',objective(F,N,y)-v)
    budget=v-sum(b*min(k,N-k) for p,t,r,g,b,k in F)
    proof(M,C,terms,budget)
    const,U,rows,extra=E
    weights=soft([(lit(i),-d) for i,d in sorted(U.items())])
    _,z=z3('linear',U,C+rows,weights)
    if z:print('linear_gap',objective(F,N,z)-v)
    base=const+sum(min(d,0) for d in U.values())
    H=max(map(abs,U.values()))
    W={i:H-d for i,d in U.items()}
    for j,l in enumerate(L):
        if j!=1:assert base+certificate(2*H,W,[C[0]]+rows+constraints(l),set())[0]//2>v
    original=C
    C=[C[0]]+constraints(L[1])
    core,arch=project({i for i,d in U.items() if not d},C+rows,Work())
    _,q=z3('projected',[i for i,d in U.items() if d],core,weights)
    if q:
        for i,positive in reversed(arch):
            q[i]=False
            q[i]=any(not satisfies(c,q) for c in positive)
        assert all(satisfies(c,q) for c in C+rows+original)
        print('projected_gap',objective(F,N,q)-v)
if __name__=='__main__':main()

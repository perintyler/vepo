from corridor330 import *
import shutil,subprocess,re
def groups(V,L):
    paths=defaultdict(set)
    for i in sorted(V):
        for p in L[i]:paths[p].add(i)
    return paths
def measure(P,X):
    a=sum(bool(r&X)for r in P.values())
    b=sum(bool(r-X)for r in P.values())
    return a+b-len(P),a,b,(a+7)//8+(b+7)//8
def allowed(C,X):return all(any((abs(x)in X)==(x>0)for x in c)for c in C)
def lit(i):return f'x{i}'if i>0 else f'(not x{-i})'
def anyof(xs):return '(or '+' '.join(lit(i)for i in xs)+')'
def card(k,xs):return '((_ at-least '+str(k)+') '+' '.join(xs)+')'
def maximize(V,C,L):
    P=groups(V,L)
    decl=[f'(declare-const x{i} Bool)'for i in sorted(V)]
    clauses=['(assert '+anyof(c)+')'for c in C]
    active=[];absent=[];mix=[]
    for p,r in sorted(P.items()):
        for row,name,idx in [(sorted(r),'a',active),([-x for x in sorted(r)],'b',absent)]:
            key=name+str(p)
            idx.append(key)
            decl.append(f'(declare-const {key} Bool)')
            clauses.append(f'(assert (= {key} {anyof(row)}))')
        if len(r)>1:mix.append(f'(and a{p} b{p})')
    cap=len(mix)
    print("labels",len(P),cap,Counter(map(len,P.values())),flush=True)
    exe=shutil.which("z3")
    assert sha256(Path(exe).read_bytes()).hexdigest()=='c6a2d7cf5387b5c8352699952a3d9527351aeddc8df30284ab7fad0afde62a70'
    used=calls=0
    def ask(rows):
        nonlocal used,calls
        if used>=7990000 or calls>=16:raise OverflowError('calls')
        calls+=1
        script='\n'.join(['(set-logic QF_FD)','(set-option :memory_max_size 320)',f'(set-option :rlimit {7990000-used})']+decl+clauses+['(assert '+row+')'for row in rows]+['(check-sat)','(get-info :all-statistics)'])
        assert len(script)<8*1024**2
        with subprocess.Popen([exe,'-in'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)as proc:
            def run(s):
                proc.stdin.write(s+'\n(echo "end")\n')
                proc.stdin.flush()
                out=[]
                while True:
                    line=proc.stdout.readline().strip()
                    if line=='end':return ' '.join(out)
                    assert line and 'error'not in line,line
                    out.append(line)
            try:
                result=run(script)
                used+=int(re.search(r':rlimit-count\s+([0-9]+)',result)[1])
                print("test",calls,result.split()[0],used,flush=True)
                if result.startswith('unsat'):return None
                assert result.startswith('sat')
                reply=run('(get-value ('+' '.join(lit(i)for i in sorted(V))+'))')
                M={int(i):v=='true'for i,v in re.findall(r'\(x(\d+) (true|false)\)',reply)}
                assert M.keys()==V
                X={i for i in M if M[i]}
                assert allowed(C,X)
                return X
            finally:
                proc.stdin.write('(exit)\n');proc.stdin.flush()
                assert proc.wait()==0
    for k in range(cap,max(-1,cap-16),-1):
        X=ask([card(k,mix)]if k else [])
        if X is not None:break
    if X is None:return
    z,a,b,peak=measure(P,X)
    assert z==k
    bound=min(2*((len(P)+7)//8),(len(P)+z+14)//8)
    print("mixed",z,a,b,peak,bound)
    if peak<bound:
        pairs=[(i,bound-i)for i in range(1,bound)if max(i,bound-i)<=(len(P)+7)//8]
        test='(or '+' '.join('(and '+card(8*i-7,active)+' '+card(8*j-7,absent)+')'for i,j in pairs)+')'
        Z=ask([test])
        if Z!=None:
            assert measure(P,Z)[3]==bound
            X=Z
    print("witness",measure(P,X),hex(sum(1<<i for i in X)))
if __name__=='__main__':
    _,_,_,V,C,L=data()
    maximize(V,C,L)

from overlap476 import *
import subprocess,re,hashlib

def encode(D,L):
    var={}
    text=[]
    def declare(v):
        text.append('(declare-const '+v+' Bool)')
        return v
    def clause(n,m):
        return '(or '+' '.join(var[n,b.bit_length()-1] for b in bits(m))+')'
    def hard(phi):
        L.charge('hard',1,2000000)
        text.append('(assert '+phi+')')
    groups={}
    for n,(s,W,R) in D.items():
        for i in range(len(W)):var[n,i]=declare('a'+str(len(var)))
        for m in sorted(set(v[1] for v in R.values())):hard(clause(n,m))
    def exact(n,m):
        g=(n,tuple(sorted(m)))
        if g not in groups:
            v=groups[g]=declare('g'+str(len(groups)))
            for a in g[1]:hard('(=> '+v+' '+clause(n,a)+')')
        return groups[g]
    for i,j in combinations(D,2):
        s=D[i][0]&D[j][0]
        def table(n):
            row=defaultdict(set)
            L.charge('project',len(D[n][2]))
            for x,(v,_) in D[n][2].items():row[s&x].add(v)
            return row
        A,B=table(i),table(j)
        assert A.keys()==B.keys()
        for z in sorted(A):
            hard('(or '+exact(i,A[z])+' '+exact(j,B[z])+')')
    for (n,i),name in var.items():
        text.append(f'(assert-soft (not {name}) :weight {D[n][1][i]})')
    text+=['(check-sat)','(get-objectives)','(get-value ('+' '.join(var.values())+'))','(get-info :all-statistics)']
    L.charge('soft',len(var))
    L.charge('gate',len(groups))
    src='\n'.join(text)+'\n'
    L.charge('bytes',len(src))
    return src,var

def solve(D,L,detail=False):
    src,var=encode(D,L)
    if detail:print('input',hashlib.sha256(src.encode()).hexdigest(),dict(L),flush=True)
    p=subprocess.run(['z3','-in','-memory:320','rlimit=40000000'],input=src,text=True,capture_output=True)
    out=p.stdout
    stats=dict(re.findall(r':(rlimit-count|sat-conflicts|sat-decisions|sat-propagations-2ary|sat-propagations-nary|maxsat-cores)\s+(\d+)',out))
    if detail:print('status',p.returncode,out.splitlines()[0],stats,p.stderr[:200])
    if p.returncode or not out.startswith('sat\n'):return None
    objective=int(re.search(r'\(objectives\s+\(\s*(\d+)\)',out)[1])
    plan=Counter()
    found=dict(re.findall(r'\((a\d+) (true|false)\)',out))
    assert len(found)==len(var)
    for (n,i),v in var.items():
        if found[v]=='true':plan[n]|=1<<i
    assert objective==sum(w for n,(_,W,_) in D.items() for i,w in enumerate(W) if plan[n]>>i&1)
    fail={}
    for n,(s,W,row) in D.items():
        assert all(plan[n]&v for u,v in row.values())
        fail[n]=s,[x for x,(u,v) in row.items() if not plan[n]&u]
    assert not any(conflict(fail[i],fail[j],L) for i,j in combinations(D,2))
    return objective,dict(plan)

def collect(M,L):
    s=M.optional
    R={}
    L.charge('rows',1<<s.bit_count(),2000000)
    L.charge('scores',sum(map(len,M.roots))<<s.bit_count())
    for x in subsets(s):
        values=[sum(v[m&x] for m,v in col) for col in M.roots]
        v=min(values)
        R[x]=tuple(sum(1<<i for i,w in enumerate(values) if w<=v+b) for b in (0,1))
    return s,M.prices,R

def main():
    L,A,W=Work(),Work(),Work()
    names,data0,fixed,C,ts=lazydata(sys.argv[1],W)
    D={}
    constant=0
    for n,t in ts.items():
        M=make(t,C,W)
        p,q=local(M,A,1)
        if p[0]==q[0]:constant+=p[0]
        else:D[n]=collect(M,L)
    print('models',len(ts),len(D),constant,dict(A),dict(W),flush=True)
    z=solve(D,L,True)
    if z:print('result',constant+z[0],z)
    print(dict(L))
if __name__=='__main__':main()

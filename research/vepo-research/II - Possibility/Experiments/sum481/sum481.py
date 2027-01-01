from elim481 import *
from local476 import combine
from operator import add
def solve(D,B,L,detail=False):
    src,var=encode(D,B,L)
    if detail:print('input',hashlib.sha256(src.encode()).hexdigest(),dict(L),flush=True)
    p=subprocess.run(['z3','-in','-memory:256','rlimit=40000000'],input=src,text=True,capture_output=True)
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
    F=[]
    for n,(s,W,row) in D.items():
        F.append((s,{x:next(i for i,v in enumerate(r) if v&plan[n]) for x,r in row.items()}))
    V=Work()
    peak=eliminate(F,add,max,V)
    assert peak<=B
    if detail:print('check',peak,dict(V))
    return objective,dict(plan)
def collect(M,B,L):
    s=M.optional
    R={}
    L.charge('rows',1<<s.bit_count(),400000)
    L.charge('scores',sum(map(len,M.roots))<<s.bit_count())
    for x in subsets(s):
        values=[sum(v[m&x] for m,v in col) for col in M.roots]
        v=min(values)
        R[x]=tuple(sum(1<<i for i,w in enumerate(values) if w<=v+b) for b in range(B+1))
    return s,M.prices,R
def main():
    W,A=Work(),Work()
    names,data0,fixed,C,ts=lazydata(sys.argv[1],W)
    models={n:make(t,C,W) for n,t in ts.items()}
    curves={n:local(M,A,2) for n,M in models.items()}
    print('models',len(ts),dict(A),dict(W),flush=True)
    print('local',[v[:2] for v in combine(curves,2,A)])
    for B in [1,2]:
        L=Work()
        try:
            constant=sum(r[0][0] for n,r in curves.items() if r[0][0]==r[B][0])
            D={n:collect(models[n],B,L) for n,r in curves.items() if r[0][0]>r[B][0]}
            print('B',B,'constant',constant,'tables',len(D),flush=True)
            z=solve(D,B,L,True)
            if z:print('result',constant+z[0],z)
        except OverflowError as e:print('cap',str(e))
        finally:print(dict(L),flush=True)
if __name__=='__main__':main()

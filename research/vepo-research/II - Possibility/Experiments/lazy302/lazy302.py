from three301 import *
from collections import deque
def compile302(path,C,limits,D):
    sub,S,M=grouped(path,C,D)
    ev=[(p,j) for p in sorted(limits)for j in range(limits[p])]
    fixed={(i,i-1)for i,(p,j)in enumerate(ev)if j}
    names=[];rows=[];by=defaultdict(list);Q={};R={}
    def bit(x):
        names.append(x)
        rows.append('(declare-const '+x+' Bool)')
        return x
    def add(x):rows.append('(assert '+x+')')
    def anyof(args):return '(or '+' '.join(args)+')'
    for v,p in sorted(sub.items()):
        a,b=D[v]
        q=Q[v]={ev.index((p,j)):'true'if a==b else bit('q%d_%d'%(v,j))for j in range(a,b+1)}
        for e,x in q.items():by[e].append(x)
        if a!=b:
            add(anyof(q.values()))
            add('((_ at-most 1) '+' '.join(q.values())+')')
    for e in range(len(ev)):
        if not by[e]:add('false')
        elif 'true'not in by[e]:add(anyof(by[e]))
    for c in S:
        a,b=sides(c)
        terms=set()
        for x,y in product(a,b):
            for (i,r),(j,s)in product(Q[x].items(),Q[y].items()):
                if ev[i][0]==ev[j][0]:
                    if i<j:continue
                    t='true'
                else:
                    if (i,j)not in R:R[i,j]=bit('e%d_%d'%(i,j))
                    t=R[i,j]
                terms.add('(and '+r+' '+s+' '+t+')')
        add(anyof(sorted(terms))if terms else 'false')
    def decode(model):
        E={e for e,r in R.items()if model[r]}
        assigned=defaultdict(list)
        for v,q in Q.items():
            j,=[i for i,x in q.items()if x=='true'or model[x]]
            assigned[j].extend(M[v])
        assert len(assigned)==len(ev)
        return E,assigned
    return '\n'.join(rows),names,ev,fixed,R,decode

def inspect302(ev,fixed,E,k,w):
    w.charge('graph',len(ev)+len(fixed)+len(E))
    G={i:[]for i in range(len(ev))}
    for a,b in sorted(fixed|E):G[a].append(b)
    steps=scc(G)[::-1]
    bad=[r for r in steps if len(r)>k or len({ev[i][0]for i in r})<len(r)]
    return steps,bad
def conflict(ev,fixed,E,k,w,row):
    # Drop each suspect if some bad component remains in this restricted graph.
    Z=set(row)
    cut={(a,b)for a,b in E if a in Z and b in Z}
    assert inspect302(ev,fixed,cut,k,w)[1]
    for e in sorted(cut):
        if inspect302(ev,fixed,cut-{e},k,w)[1]:cut.remove(e)
    assert cut and inspect302(ev,fixed,cut,k,w)[1]
    return sorted(cut)
def solve302(path,C,limits,D,k,w,cap=300):
    text,names,ev,fixed,R,decode=compile302(path,C,limits,D)
    assert len(text)<8*1024**2
    print("encoding",len(text),len(names),len(R),sha256(text.encode()).hexdigest(),flush=True)
    exe=shutil.which("z3")
    assert sha256(Path(exe).read_bytes()).hexdigest()=='c6a2d7cf5387b5c8352699952a3d9527351aeddc8df30284ab7fad0afde62a70'
    with subprocess.Popen([exe,'-in'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)as proc:
        def ask(s):
            proc.stdin.write(s+'\n(echo "end")\n')
            proc.stdin.flush()
            out=[]
            while True:
                line=proc.stdout.readline()
                if line=='end\n':break
                assert line and 'error'not in line,line
                out.append(line)
            return ''.join(out).strip()
        try:
            assert not ask('(set-logic QF_FD)\n(set-option :memory_max_size 320)\n'+text)
            work=0
            for j in range(cap):
                if work>=7999000:break
                status=ask('(set-option :rlimit %s)\n(check-sat)'%(8000000-work))
                stats=ask('(get-info :all-statistics)')
                work=int(re.search(r':rlimit-count\s+([0-9]+)',stats)[1])
                if status!='sat':
                    print("halt",j,work,status);return status,None
                data=ask('(get-value ('+' '.join(names)+'))')if names else ''
                model={v:x=='true'for v,x in re.findall(r'\((\w+) (true|false)\)',data)}
                assert set(model)==set(names)
                E,A=decode(model)
                steps,bad=inspect302(ev,fixed,E,k,w)
                if not bad:
                    Q=[[v for i in r for v in A[i]]for r in steps]
                    assert max(verify(path,C,Q,w))<=k
                    assert Counter(p for row in Q for p in set(path[i]for i in row))==limits
                    print("success",j,work,len(Q),w)
                    return 'sat',Q
                cuts=[conflict(ev,fixed,E,k,w,row)for row in bad]
                print("reject",j,work,len(E),list(map(len,bad)),list(map(len,cuts)),flush=True)
                assert not ask('\n'.join('(assert (not (and '+' '.join(R[e]for e in cut)+')))'for cut in cuts))
            print('cutoff',work);return 'unknown',None
        finally:
            if proc.poll()is None:
                proc.stdin.write('(exit)\n')
                proc.stdin.flush()
            assert proc.wait()==0
if __name__=='__main__':
    D,path,B,L,C=build(sys.argv[1],Work())
    w=Work()
    Y=list(candidates(path,C,w))
    for limits,domains in Y[:2]:
        status,Q=solve302(path,C,limits,domains,8,w)
        if Q:
            best=compress(path,C,Q,w)
            assert Counter(p for row in best for p in set(path[i]for i in row))==limits
            data=json.dumps(best).encode()
            print('packed',len(best),sha256(data).hexdigest())
            (Path(sys.argv[2])/'steps.json').write_bytes(data)
            break

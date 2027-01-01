from domains301 import *
from pack301 import project292,pack
def encode(path,C,limits,domains,H,k):
    sub,S,M=grouped(path,C,domains)
    rows=['(set-logic QF_FD)','(set-option :rlimit 8000000)','(set-option :memory_max_size 320)']
    names=[]
    def bit(x):
        rows.append('(declare-const '+x+' Bool)')
        names.append(x)
        return x
    def add(x):rows.append('(assert '+x+')')
    def anyof(args):return '(or '+' '.join(args)+')'
    by=defaultdict(list)
    Q={}
    for v,p in sorted(sub.items()):
        a,b=domains[v]
        Q[v]={j:'true'if a==b else bit('q%d_%d'%(v,j))for j in range(a,b+1)}
        for j,x in Q[v].items():by[p,j].append(x)
        if a!=b:
            add(anyof(Q[v].values()))
            add('((_ at-most 1) '+' '.join(Q[v].values())+')')
    events=[(p,j)for p,n in limits.items()for j in range(n)]
    for e in events:
        assert by[e]
        add(anyof(by[e]))
    def at(p,t,b):
        if t==0:return 'false'
        if t==H:return 'true'
        return 'x%d_%d_%d'%(p,t,b)
    for t in range(1,H+1):
        load=[]
        for p,b in events:
            a,z=at(p,t-1,b),at(p,t,b)
            if t<H:bit(z)
            add('(=> '+a+' '+z+')')
            if b:add('(=> '+z+' '+at(p,t-1,b-1)+')')
            load.append('(and '+z+' (not '+a+'))')
        if len(load)>k:add('((_ at-most '+str(k)+') '+' '.join(load)+')')
        if t==H:continue
        def ref(v):
            p=sub[abs(v)]
            r=Q[abs(v)]
            x=at(p,t,min(r))if len(r)==1 else anyof('(and '+a+' '+at(p,t,b)+')'for b,a in r.items())
            return x if v>0 else '(not '+x+')'
        for c in S:add(anyof(ref(v)for v in c))
    text='\n'.join(rows+['(check-sat)'])+'\n'
    assert len(text)<15*1024**2
    def steps(model):
        order=[[]for _ in range(H)]
        for v,p in sub.items():
            b,=[j for j,x in Q[v].items()if x=='true'or model[x]]
            t=next(t for t in range(1,H+1)if t==H or model[at(p,t,b)])
            order[t-1].extend(M[v])
        return order
    return text,names,steps
def attempt(path,clauses,limits,domains,H,k,save=None):
    smt,names,steps=encode(path,clauses,limits,domains,H,k)
    exe=shutil.which("z3")
    assert sha256(Path(exe).read_bytes()).hexdigest()=='c6a2d7cf5387b5c8352699952a3d9527351aeddc8df30284ab7fad0afde62a70'
    p=subprocess.Popen([exe,'-in'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    p.stdin.write(smt)
    p.stdin.flush()
    flag=p.stdout.readline().strip()
    query='(get-value ('+' '.join(names)+'))\n'if flag=='sat'and names else '(get-info :reason-unknown)\n'if flag=='unknown'else ''
    data,err=p.communicate(query)
    print("query",H,k,len(smt),sha256(smt.encode()).hexdigest(),flag,flush=True)
    if save is not None:
        save.with_suffix('.smt2').write_text(smt+query)
        save.with_suffix('.out').write_text(flag+'\n'+data+err)
    if flag=='unknown':print("reason",data.strip())
    assert flag in ['sat','unsat','unknown'] and not err and p.returncode==0,(flag,data[:300],err[:300])
    if flag!='sat':return flag,None
    model={v:x=='true'for v,x in re.findall(r'\((\w+) (true|false)\)',data)}
    assert set(model)==set(names)
    Q=steps(model)
    w=Work()
    val=verify(path,clauses,Q,w)
    assert max(val)<=k
    for j in range(H+1):
        on=set(v for row in Q[:j]for v in row)
        assert all(any((abs(x)in on)==(x>0)for x in c)for c in clauses)
    times=Counter(p for C in Q for p in set(path[v]for v in C))
    assert all(n==limits[p]for p,n in times.items())
    assert sum(map(len,Q))==len(path)
    print('witness',sum(times.values()),val,w)
    if save is not None:save.with_suffix('.json').write_text(json.dumps(Q))
    return flag,Q

def compress(path,C,Q,w):
    source=list(filter(bool,Q))
    best=source
    rng=Random(298)
    for j in range(120):
        P,L,rows=project292(path,C,source,w,rng if j>=8 else None)
        Q=pack(P,L,rows,j%2,(j//2)%4,rng,w)
        verify(path,C,Q,w)
        if len(Q)<len(best):best=Q
        assert len(best)>=21
        if len(best)==21:break
    print("compress",len(source),len(best),j,w)
    return best
if __name__=='__main__':
    D,path,B,L,C=build(sys.argv[1],Work())
    w=Work()
    Y=list(candidates(path,C,w))
    print('all',len(Y),w)
    for j,(limits,domains)in enumerate(Y[:2]):
        status,Q=attempt(path,C,limits,domains,37,8,Path(sys.argv[2])/str(j))
        if Q:
            best=compress(path,C,Q,w)
            assert Counter(p for row in best for p in set(path[i]for i in row))==limits
            data=json.dumps(best).encode()
            print('success',len(best),sha256(data).hexdigest())
            (Path(sys.argv[2])/'steps.json').write_bytes(data)
            break

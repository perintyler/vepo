from cores290 import *
import re,shutil
def encode(path,clauses,omit,H,k):
    sub,C,M=substitute(path,clauses,omit)
    rows=['(set-logic QF_FD)','(set-option :rlimit 8000000)','(set-option :memory_max_size 320)']
    names=[]
    def bit(x):
        rows.append('(declare-const '+x+' Bool)')
        names.append(x)
        return x
    def add(x):rows.append('(assert '+x+')')
    def anyof(args):return '(or '+' '.join(args)+')'
    repeated=set(labels(omit))
    files=sorted(set(path.values()))
    switches={p:[v for v,x in sub.items()if x==p]for p in files}
    for p in sorted(repeated):
        choices=[bit('q%d'%v)for v in switches[p]]
        add(anyof(choices))
        add(anyof('(not '+x+')'for x in choices))
    def at(p,t,b):
        if t==0:return 'false'
        if t==H:return 'true'
        return 'x%d_%d_%d'%(p,t,b)
    for t in range(1,H+1):
        load=[]
        for p in files:
            for b in range(1+int(p in repeated)):
                a,z=at(p,t-1,b),at(p,t,b)
                if t<H:bit(z)
                add('(=> '+a+' '+z+')')
                if b:add('(=> '+z+' '+at(p,t-1,0)+')')
                load.append('(and '+z+' (not '+a+'))')
        if len(load)>k:add('((_ at-most '+str(k)+') '+' '.join(load)+')')
        if t==H:continue
        def ref(v):
            p=sub[abs(v)]
            x=at(p,t,0)
            if p in repeated:x='(ite q%d %s %s)'%(abs(v),x,at(p,t,1))
            return x if v>0 else '(not '+x+')'
        for c in C:add(anyof(ref(v)for v in c))
    text='\n'.join(rows+['(check-sat)'])+'\n'
    assert len(text)<15*1024**2
    def steps(model):
        order=[[]for _ in range(H)]
        for v,p in sub.items():
            b=int(p in repeated and not model['q%d'%v])
            t=next(t for t in range(1,H+1)if t==H or model[at(p,t,b)])
            order[t-1].extend(M[v])
        return order
    return text,names,steps
def attempt(path,clauses,omit,H,k,save=None):
    smt,names,steps=encode(path,clauses,omit,H,k)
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
    assert all(n==1+(omit>>p&1)for p,n in times.items())
    assert sum(map(len,Q))==len(path)
    print('witness',sum(times.values()),val,w)
    if save is not None:save.with_suffix('.json').write_text(json.dumps(Q))
    return flag,Q

def free291():return sum(1<<i for i in [12,17,28,131,133,141,158,160,165,179,188,191])
if __name__=='__main__':
    D=read(sys.argv[1])
    cuts,failed=bounds(D)
    path,blocks,clauses=compile_model(D,cuts,set(),True,Work())
    for h in [37,21]:
        flag,Q=attempt(path,clauses,free291(),h,8,Path(sys.argv[2])/str(h))
        if Q:
            for i,row in blocks.items():
                active=set()
                for C in [[]]+Q:
                    active.update(C)
                    parts=[v for g,v in row if not g or (abs(g)in active)==(g>0)]
                    assert all(s.endswith(b'\n')for s in parts[:-1])
                assert b''.join(parts)==D[1].get(sorted(set().union(*D))[i],b'')

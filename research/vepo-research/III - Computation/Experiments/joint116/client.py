from functools import cache
@cache
def f(n,d,k):
    if not n:return 0
    if not k:return 10**9
    if not d or n<=k:return 0
    return min(max(q-1+f(n-1,d-1,k),f(n-q,d,k-1)) for q in range(1,n+1))

import math
from itertools import combinations
@cache
def choose(n,d,k):
    assert k>0
    if k==1 or not d:return n
    return min(range(1,n+1),key=lambda q:max(q-1+f(n-1,d-1,k),f(n-q,d,k-1)))

from policy import Solver
joint=Solver()
def collect(pin,registered,shared,orders,ask,how):
    # Only input to the strategy from current state is the native answer.
    paths=list(registered)
    done={}
    bad={}
    certain=set()
    pending=paths.copy()
    log=[]
    cap=2
    errors=0
    attempts=0
    b=6
    sent=0
    global_error=None
    while pending:
        if how=='joint':
            u=[p for p in pending if p not in certain]
            h=[p for p in pending if p in certain]
            opt,a,c=joint.plan(len(u),len(h),3-errors,cap,b)
            assert opt<100 and a+c>0
            q=a+c
            pending=u[:a]+h[:c]+u[a:]+h[c:]
        elif how=='single':q=1
        elif how=='all':q=len(pending)
        elif how=='fixed':q=sum(p in paths[:3] for p in pending) or len(pending)
        else:q=choose(len(pending),3-errors,cap)
        if how in ('defer','all','fixed'):pending[:q]=sorted(pending[:q],key=lambda p:p in certain)
        batch=pending[:q]
        sent+=q
        row=ask([pin],batch)
        log.append(dict(paths=batch,row=row))
        result,=row['report']['results']
        assert result['delta_id']==pin and result['draft'] is None
        if result['status']=='unavailable':
            msg=result['error']
            if any(k in msg for k in shared):
                global_error=row['report']
                break
            failed,=[p for p in batch if registered[p] in msg]
            idx=batch.index(failed)
            assert failed not in certain
            b-=q-1
            attempts+=idx+1
            errors+=1
            certain.update(batch[:idx])
            bad[failed]=row['report']
            pending.remove(failed)
        else:
            attempts+=q
            assert [f['path'] for f in result['files']]==batch
            for f in result['files']:
                assert f['digest']==registered[f['path']] and f['executable']==False
                done[f['path']]=f
            del pending[:q]
            if how in ('defer','adaptive','joint'):cap-=1
    def project(order):
        if global_error:return global_error
        out=[]
        for path in order:
            if path in bad:return bad[path]
            out.append(done[path])
        status='parse_error' if any(p['issue'] is not None for p in out) else 'clean'
        return dict(tool='tree-sitter',results=[dict(delta_id=pin,draft=None,status=status,files=out)])
    assert how=='single' or len(log)<=errors+(1 if how=='all' else 2)
    if how=='joint':assert b>=0 and attempts<=10
    return dict(log=log,reports=[project(o) for o in orders],calls=len(log),sent=sent,attempts=attempts,parses=sum(e['row']['parses'] for e in log))


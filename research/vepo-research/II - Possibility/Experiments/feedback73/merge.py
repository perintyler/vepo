from suffix import *
import resource,sys
def robust(rows,E,V,Q,F,w,bound=None,init=None):
    if bound is None: bound=suffix(rows,E,Q,w)
    local=[]
    for row in rows:
        level={}
        for k in range(min(Q,row[-1][2])+1):
            for j in range(min(k,F)+1):
                opts=[]
                for c,f,r in row:
                    x=f+max(0,min(k,r)-j)
                    if not opts or x>opts[-1][1]: opts.append((c,x))
                level[k,j]=tuple(opts)
        local.append(level)
    def dominates(hard,easy):
        # Every alternative of hard is covered by a weakly easier one in easy.
        for e,v in hard:
            if not any(b>=e and t<=v for b,t in easy): return False
        return True
    def step(i,rem,k,family):
        result=[]
        for f in range(F,-1,-1):
            cap=max(0,rem-f)
            out=[]
            for j in range(min(k,F-f)+1):
                for front in family[f+j]:
                    limit(w,'edges',1,2500000)
                    best={}
                    opts=local[i][k,j]
                    limit(w,'ops',len(front)*len(opts),10000000)
                    for e,v in front:
                        for c,x in opts:
                            if c>e: break
                            t=(v+x-1)//x
                            if t<=bound[i+1][e-c][cap] and t<best.get(e-c,V+1): best[e-c]=t
                    if not best: return None
                    cand=[]
                    for e in sorted(best,reverse=True):
                        if not cand or best[e]<cand[-1][1]: cand.append((e,best[e]))
                    z=tuple(cand)
                    if any(dominates(a,z) for a in out): continue
                    out=[a for a in out if not dominates(z,a)]
                    out.append(z)
            result.append(tuple(sorted(out)))
        return tuple(result[::-1])
    memo=set()
    def search(i,q,family):
        key=(i,q,family)
        if key in memo: return None
        if i==len(rows): return ()
        limit(w,'states',1,150000)
        limit(w,'labels',sum(len(t) for g in family for t in g),1000000)
        if w['states']%512==0:
            rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
            assert rss*(1 if sys.platform=='darwin' else 1024)<220*1024**2
        for k in range(min(rows[i][-1][2],q)+1):
            child=step(i,q-k,k,family)
            if child is None: continue
            result=search(i+1,q-k,child)
            if result is not None: return (k,)+result
        memo.add(key)
    if init is None: init=((),)*F+((((E,V),),),)
    return search(0,Q,init)
def roster(data):
    priority=['hunk_lift','lifecycle_chaos','vfs_server','git/src/lib','json_lift','cli/src/mount','warm_target','project/src/lib','linux_fuse','qa_pipelines','mac_fskit','e2e','lease_client','publish','mcp/src/lib','vfs_engine']
    names=[next(p for p in data if x+'.rs' in p) for x in priority]
    return names+sorted(set(data)-set(names))
if __name__=='__main__':
    data=load()
    names=roster(data)
    rows=[data[p] for p in names]
    w=Counter()
    try: print(robust(rows,20,V,int(sys.argv[1]),2,w))
    finally: print(w,flush=True)

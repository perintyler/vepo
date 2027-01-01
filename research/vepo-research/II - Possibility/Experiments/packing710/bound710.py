from greedy710 import *
def optimize(G,w):
    memo={}
    def visit(left):
        if not left:return frozenset()
        if left in memo:return memo[left]
        w.charge('states',1,150000)
        near={i:G[i]&left for i in left}
        w.charge('cells',sum(len(v)+1 for v in near.values()),2000000)
        order=sorted(left,key=lambda i:(len(near[i]),i))
        for i in order:
            w.charge('work',len(near[i])**2)
            if all(near[i]-{t}<=near[t] for t in near[i]):
                best=visit(left-near[i]-{i})|{i}
                break
        else:
            i=order[-1]
            best=max(visit(left-near[i]-{i})|{i},visit(left-{i}),key=len)
        memo[left]=best
        return best
    return visit(frozenset(G))

def verify(opts,rows,G,w):
    blocked=[(i,) for i in opts if i not in G]
    conflicts=[(i,j) for i in sorted(G) for j in sorted(G[i]) if i<j]
    for cases in (blocked,conflicts):
        for j in range(0,len(cases),128):
            assert all(refuted(rows,cases[j:j+128],w))
    return len(blocked),len(conflicts)
if __name__=='__main__':
    args,opts,rows,G=input_data()
    w=Work()
    s=optimize(G,w)
    print("independent",len(s),sorted(s),dict(w))
    assert all(G[i].isdisjoint(s) for i in s)
    print('check',verify(opts,rows,G,w),dict(w))
    result=greedy(args,opts,rows,G,list(sorted(s))+list(sorted(set(G)-s)))
    if result:
        x,sel=result
        print('cert',json.dumps([sorted(i for i in x if x[i]),sel]))
        data=(x,*args[1:],sel)
        c=test(*data)
        n=exact(*data)
        assert n is None or n>=1<<len(c)

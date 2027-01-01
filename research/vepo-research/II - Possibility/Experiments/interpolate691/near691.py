from check691 import *
def neighbors(a,H,least,out,V):
    groups=defaultdict(dict)
    w=Work()
    rows=sorted(V,key=lambda r:(len(r),r))
    def test(o):
        for r in rows:
            seen=False
            for t in r:
                w.charge('literal',1)
                if (abs(t)-6000 in o)==(t>0):
                    seen=True
                    break
            if not seen:return False
        return True
    assert test(a.input)
    for i in sorted(a.x):
        w.charge('base',len(a.B))
        x=toggle(a.x,{i})
        if not valid(x,a.B):continue
        o=labels(x,a.obs)
        if o==a.input:continue
        groups[test(o)].setdefault(frozenset(o),i)
    print('neighbor',[(k,len(group)) for k,group in sorted(groups.items())],dict(w))
    assert set(groups)=={True,False}
    for result,g in sorted(groups.items()):
        count=0
        w=Work()
        direct=Work()
        for o,i in sorted(g.items(),key=lambda kv:kv[1]):
            if count==16:break
            x=toggle(a.x,{i})
            before=w['literal']
            assert test(o)==result
            try:
                p=Pair(x,a.B,a.F,a.D,a.K)
                effects={(c,frozenset(z^p.input)) for c,v in p.images().items() for z in v}
            except OverflowError as e:
                print('unknown',i,repr(e));continue
            assert ({d for c,d in effects}=={d for c,d in out})==result==(effects==set(out))
            if result:
                y=x|{abs(t):t>0 for t in least}
                assert labels(y,a.obs)==o
                for (c,d),[(m,_) ] in out.items():
                    u=toggle(y,m)
                    assert valid(u,a.F) and labels(u,a.obs)==o^d
            for k,n in p.w.items():direct.charge(k,n)
            print('agree',i,len(o^a.input),w['literal']-before,p.w['scan'],len(effects))
            count+=1
        print('compare',result,count,dict(w),dict(direct))
if __name__=='__main__':
    a,H,out=region()
    least,keep=trim(a,H,Work())
    lists=compile_all(a,H,keep)
    V=check(a,H,keep,lists)
    neighbors(a,H,least,out,V)

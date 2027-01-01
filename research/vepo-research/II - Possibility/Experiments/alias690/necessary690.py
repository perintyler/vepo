from reduce690 import *
def allaliases(a,H,least,keep,out):
    w=Work()
    trials=0
    missing=set(least)
    for t in sorted(least):
        if t not in missing:continue
        x=model(set(a.x),sorted(a.B|keep),(t,),[{i for i in a.x if a.x[i]}],w)
        if not x:continue
        y=x|{abs(i):i>0 for i in least}
        assert valid(x,a.B|keep) and not holds(x,t)
        assert valid(y,H) and labels(y,a.obs)==labels(x,a.obs)
        assert {i for i in x if x[i]!=y[i]}=={abs(i) for i in least if not holds(x,i)}
        p=Pair(x,a.B,a.F,a.D,a.K)
        effects={(c,frozenset(o^p.input)) for c,v in p.images().items() for o in v}
        assert effects==set(out)
        changes=sorted(i for i in x if x[i]!=a.x[i])
        print('alias',t,len(p.input^a.input),p.w['scan'],p.w['states'],changes)
        trials+=1
        missing={i for i in missing if holds(x,i)}
    print('summary',trials,sorted(missing),dict(w))
if __name__=='__main__':
    a,H,out=region()
    least,keep=trim(a,H,Work())
    allaliases(a,H,least,keep,out)

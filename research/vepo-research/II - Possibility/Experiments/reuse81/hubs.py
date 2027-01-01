from causes import *
def local(row):
    a={0}
    for x in set(row):a|={b|x for b in a}
    return [(x,sum(1<<i for i,m in enumerate(row) if not m&~x)) for x in sorted(a)]
def distribution(rows,w,kind):
    mask=[union(r) for r in rows]
    todo=set(range(len(rows)))
    seen=0
    states={(0,0):(1,())}
    while todo:
        i=min(todo,key=lambda i:(-mask[i].bit_count(),i))
        todo.remove(i)
        seen|=mask[i]
        keep=union(mask[j] for j in todo)
        nexts={}
        opts=local(rows[i]) if kind=='menus' else list(Counter(rows[i]).items())
        w['updates']+=len(opts)*len(states)
        assert w['updates']<=20000000
        for (active,cost),(size,sol) in states.items():
            assert len(nexts)+len(opts)<=50000
            for x,factor in opts:
                z=active|x
                key=z&keep,cost+(z&~keep).bit_count()
                old=nexts.get(key,(0,()))[0]
                if kind=='menus':
                    if size*factor.bit_count()>old:nexts[key]=size*factor.bit_count(),sol+((i,factor),)
                else:nexts[key]=old+size*factor,()
        w['peak']=max(w['peak'],len(nexts))
        assert w['peak']<=200000
        states=nexts
    return {k:v for (_,k),v in states.items()}
def greedy(rows,k):
    from fractions import Fraction
    m=0
    def score(m):
        return math.prod(sum(not x&~m for x in row) for row in rows)
    base=score(0)
    while True:
        possible={m|x for row in rows for x in row if x&~m and (m|x).bit_count()<=k}
        if not possible:return base
        _,base,m=max((Fraction(score(s)-base,(s^m).bit_count()),score(s),s) for s in possible)
def run(n,rows):
    w=Counter()
    hist=distribution(rows,w,'single')
    profile=distribution(rows,w,'menus')
    assert sum(v for v,z in hist.values())==max(v for v,z in profile.values())==2028876595200
    print('spectrum',len(hist),max(hist),max(profile),w)
    for k in sorted({0,1,5,10,25,50,n//10,n//2,n}):
        v,m=max(v for c,v in profile.items() if c<=k)
        g=greedy(rows,k)
        assert v>=g
        print(k,sum(x for c,(x,z) in hist.items() if c<=k),v,g)
    return [hist,profile]
if __name__=='__main__':
    for name in ['1','10000']:
        n,f,c=json.loads(Path(name+'.json').read_bytes())
        for kind,rs in [('fine',f),('coarse',c)]:
            print(name,kind)
            result=run(n,rs)
            Path(sys.argv[1],name+kind+'.json').write_text(json.dumps(result))

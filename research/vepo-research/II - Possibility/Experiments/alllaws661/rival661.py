from part661 import *
def rival(p,V,F,T,D,G,prior):
    B=F|G
    A,U=seed(p)
    full=Projection(V,sorted(B|T),D)
    weak=Projection(V,sorted(B|A),D)
    w=Work()
    target,H=subsets(full,weak,D,w)
    try:
        tests=requirements(target,*joint(V,B|A,H,sorted(T-A),w),w)
        menu=cuts(tests,w)
        C=next(json.loads(l[6:])[3] for l in Path(__file__).with_name("part.log").read_text().splitlines() if l.startswith('cover ') and tuple(json.loads(l[6:])[0])==p)
        print('agree',p,len(tests),len(menu),[sorted(c) for c in menu]==[list(map(tuple,c)) for c in C])
    except (OverflowError,ValueError,AssertionError) as exc:print('unknown',p,repr(exc))
    print('work',p,dict(w))
if __name__=='__main__':
    for args in docs():rival(*args)

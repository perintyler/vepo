from masks686 import *
def h(i):return i if abs(i)==TRUE else i+3000*(1 if i>0 else -1)
def task(a,I,d):
    H={j:a.obs[j] for j in I}
    C=(a.B|signed(H,a.input))|{tuple(map(h,q)) for q in a.F|signed(H,a.input^d)}
    for j,r in a.obs.items():
        if j in I:continue
        s=tuple(map(h,r))
        C.update(tuple(-t for t in r)+(i,) for i in s)
        C.update(tuple(-t for t in s)+(i,) for i in r)
    return C
def start():
    a,S,out=active()
    I=set().union(*(d for c,d in out))
    w=Work()
    for (c,d),[(m,_)] in sorted(out.items()):
        C=task(a,I,d)
        f,res=simplify_units(sorted(C),w)
        forced={abs(i) for i in f if -h(i) in f and abs(i) in a.x}
        print('task',c,len(C),len(f),len(res),sorted(forced),sorted(m-forced))
        f.add(TRUE)
        for j in sorted(d):
            if not scope(a.obs[j])&forced:print('need',j,a.obs[j],j in a.input,[(i,i in f,-i in f,h(i) in f,-h(i) in f) for i in a.obs[j]])
        print('free',sorted(j for j in S-I if not any(-t in f for t in a.obs[j]) and not f.issuperset(a.obs[j])))
    print('work',dict(w))
    return a,S,I,out
if __name__=='__main__':start()

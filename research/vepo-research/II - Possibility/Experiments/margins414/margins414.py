from min414 import *
from functools import lru_cache
def schedule(ts,best,w):
    L=Lim()
    @lru_cache(None)
    def cost(i,x):
        t,old=ts[i]
        L.add("terms",sum(map(len,t.costs)))
        return t.choose(old^x)[0]
    def greedy(reverse):
        active=set(w)
        used=[t.opt if reverse else 0 for t,_ in ts]
        order=[]
        while active:
            def delta(key):
                i,b=key
                return cost(i,used[i]^b)-cost(i,used[i]),key
            i,b=min(active,key=delta)
            used[i]^=b
            active.remove((i,b))
            order.append((i,b))
        return order[::-1] if reverse else order
    def excess(path):
        v=best[0]
        used=[0]*len(ts)
        scores=[0]
        for j,(i,b) in enumerate(path,1):
            v+=cost(i,used[i]^b)-cost(i,used[i])
            used[i]^=b
            scores.append(v-best[j])
        assert not scores[-1] and min(scores)>=0 and all(t.opt==x for (t,_),x in zip(ts,used))
        return max(scores),scores.index(max(scores)),sum(scores)
    print("heur",*[excess(p) for p in (greedy(False),greedy(True),edf(w))],dict(L))
if __name__=="__main__":
    (a,_),(b,c)=acquire(sys.argv[1])
    ts,curves=make(a,b,c)
    best,m,out=margins(ts,curves)
    l,h=threshold(m,False),threshold(m)
    print("limits",l,h)
    for (i,x),(u,v) in windows(m,l-1).items():
        if u>v:
            t,_=ts[i]
            print("singleton",t.keys[x.bit_length()-1],v,u-1,m[i,x][0][v],m[i,x][1][u-1])
    schedule(ts,best,windows(m,h))

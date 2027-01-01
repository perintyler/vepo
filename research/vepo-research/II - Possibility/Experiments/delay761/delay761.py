from boundary760 import *
from heapq import heappush,heappop

def biased(a,delay):
    if not delay:return order(a,False)
    w=Limit()
    adj=dict.fromkeys(a.V,0)
    for c in a.rows:
        bits=sum(1<<abs(i) for i in c)
        for i in map(abs,c):adj[i]|=bits^(1<<i)
    edges=sum(x.bit_count() for x in adj.values())//2
    w.charge('edges',edges,2000000)
    heap=[]
    def push(i):
        w.charge("heap",1,2000000)
        v=int(i in a.visible)
        heappush(heap,(adj[i].bit_count()+v*delay,v,i))
    for i in adj:push(i)
    seq=[]
    width=[0,0]
    while heap:
        score,v,i=heappop(heap)
        d=score-v*delay
        if i not in adj or d!=adj[i].bit_count():continue
        b=adj.pop(i)
        width[v]=max(width[v],d)
        seq.append(i)
        w.charge("fill",d)
        for j in ids(b):
            old=adj[j]
            new=(old|b) & ~(1<<i|1<<j)
            w.charge("edges",(new&~old&((1<<j)-1)).bit_count(),2000000)
            adj[j]=new
            if new.bit_count()!=old.bit_count():push(j)
    assert len(seq)==len(a.V)
    return seq,tuple(width),0,0,w
def solve(key,args,delay=2,yes=set(),no=set()):
    gc.collect()
    memory()
    a=Reform(args)
    seq,wide,_,_,w=biased(a,delay)
    z=Histogram(seq)
    try:
        t=z.solve(a,seq,yes,no)
        print("ok",key,delay,sorted(yes),sorted(no),wide,dict(w),dict(z.w),t)
        if not yes and not no:
            ix=Nearest(*args)
            assert t[2:]==(ix.distance,ix.count)
            for source in ['moments729','peel745','boundary760']:
                prior=Path(__file__).parent.parent/source/'scope.log'
                for s in prior.read_text().splitlines():
                    if s.startswith('ok '+str(key)+' '):assert t==ast.literal_eval(s[s.rindex('('):])
        return t
    except (OverflowError,RecursionError) as e:
        print("unknown",key,delay,wide,z.phase,z.last,str(e),dict(z.w))
        return 'unknown'
if __name__=='__main__':
    for key,args in cases():
        solve(key,args)
        if key in [((8,0),j) for j in (1,2,3)]:solve(key,args,0)
        if key in ['double',((8,0),0),((8,0),8),((16,0),5),((16,0),7),((80,64),5)]:solve(key,args,8)


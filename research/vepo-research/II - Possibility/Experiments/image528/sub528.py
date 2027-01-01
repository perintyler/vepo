from count528 import *
def forget2(hidden,C,w):
    uses=defaultdict(set)
    R=set()
    assigned={}
    def put(c):
        if c in R:return
        if len(R)>=400000:raise OverflowError('rows')
        w.charge('additions',len(c),4000000)
        R.add(c)
        for i in c:uses[i].add(c)
        if c:assigned[c]=min(c,key=lambda j:len(uses[j]))
    H=set(hidden)
    stack=[]
    short=defaultdict(set)
    def insert(c):
        if c in R:return
        for t in c:
            w.charge('sub',len(short[t]))
            for r in short[t]:
                if len(r)<len(c) and all(j in c for j in r):return
        put(c)
        if c:short[assigned[c]].add(c)
    for row in sorted(C,key=lambda r:(len(r),r)):insert(row)
    while H:
        w.charge('ranking',len(H))
        i=min(H,key=lambda j:(len(uses[j])*len(uses[-j]),len(uses[j])+len(uses[-j]),j))
        H.remove(i)
        A,B=sorted(uses[i]),sorted(uses[-i])
        stack.append((i,A))
        w.charge('history',sum(map(len,A)),2000000)
        if len(A)*len(B)>10000:print('large',len(H),i,len(A),len(B),len(R))
        w.charge('resolve',len(A)*len(B),2000000)
        for c in A+B:
            R.remove(c)
            short[assigned.pop(c)].remove(c)
            for t in c:uses[t].remove(c)
        for p in A:
            for q in B:
                s=(set(p)|set(q))-{i,-i}
                w.charge('terms',len(s))
                if not any(-j in s for j in s):insert(tuple(sorted(s)))
        w['peakrows']=max(w['peakrows'],len(R))
    return sorted(R),stack
def run2():
    w=Work()
    O,H,R,active,rename=encode(*data())
    try:
        F,stack=forget2(H,R,w)
        print('after',len(F),Counter(map(len,F)).most_common(10),max(map(len,F)))
    except OverflowError as e:print('abort',e)
    finally:print(dict(w))
if __name__=='__main__':run2()

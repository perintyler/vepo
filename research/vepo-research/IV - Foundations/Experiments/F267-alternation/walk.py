from collections import deque
count=0

def walk(limit):
    global count
    # relative to the next position, values strictly below lo are all occupied
    start=(-0,frozenset(),())
    trace={start:()}
    queue=deque([start])
    best=0;last=()
    while queue:
        state=queue.popleft()
        lo,occupied,prev=state
        path=trace[state]
        candidates={z+d for z in prev[::2] for d in (1,3)} if prev else {0}
        for x in sorted(candidates):
            if count>=90000:return ('stop',len(trace),best,last)
            count+=1
            if x<lo or x in occupied:continue
            if len(prev)==3 and prev[1]-prev[2] not in (1,3) and x-prev[2] not in (1,3):continue
            new=(x,)+prev[:2]
            S=set(occupied)|{x}
            l=lo
            while l in S:S.remove(l);l+=1
            # smallest missing output must be reachable by a future input
            if not any(l-y in (1,3) for y in new):continue
            w=path+(len(path)+1+x,)
            if abs(x)>best:best=abs(x);last=w
            if max(abs(x),1-l)>limit:return ('exit',len(trace),best,w,l)
            ns=(l-1,frozenset(i-1 for i in S),tuple(y-1 for y in new))
            if ns not in trace:
                queue.append(ns)
                trace[ns]=w
    return ('finite',len(trace),best,last)
print(walk(20))
print(count)

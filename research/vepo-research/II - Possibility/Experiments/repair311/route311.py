from layer310 import *
from pack311 import compress
def generate(D,path,B,C,Q):
    verify(path,C,Q,Work())
    assert sorted(i for row in Q for i in row)==sorted(path)
    paths=sorted(set().union(*D))
    batches=[sorted({path[i]for i in row})for row in Q]
    times=defaultdict(list)
    when={}
    for j,batch in enumerate(batches):
        for p in batch:times[p].append(j)
        for i in Q[j]:when[i]=len(times[path[i]])
    partial={}
    for i,T in times.items():
        if len(T)>1:
            partial[str(i)]=[[0 if not g else (1 if g>0 else -1)*when[abs(g)],len(b)]for g,b in B[i]]
    R=dict(refs=['6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b','d6036f206787580a4b0f6d8548b43e1579589ecf'],batches=batches,fragments=partial)
    return R,D

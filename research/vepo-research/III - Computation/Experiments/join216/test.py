import sys,gzip,json,random
from pathlib import Path
from collections import Counter
from proof import Proof,norm
from join import Join
print(sys.version)
X=Path(__file__).parent
with gzip.open(X.parent/'split206'/'raw1.json.gz') as f:d=json.load(f)
docs=[s.encode() for s in d['samples']]
with gzip.open(X.parent/'leaf215'/'payload1.json.gz') as f:payload=json.load(f)
assert payload['entries'][:64]==d['samples'][:64]
def rec(i):
    a=d['forced'][i]
    return dict(ok=True,i=i,row=a,issue=a.split('\t')[-1])
used=Counter()
def charge(k,n=1):
    used[k]+=n
    assert used[k]<=5000000
def compare(name,group,P,suppress=None):
    J=Join(group)
    A=Proof(group,True)
    C=Counter()
    memo={}
    answers=[]
    def scalar(i,T):
        for q,p,u in T:
            C['calls']+=1
            node=A.tree.get(q)
            while node is not None and None not in node:
                C['bytes']+=1
                node=node.get(A.docs[i][p])
                p+=1
            if node is None or norm(q,node[None])!=u:return False
        return True
    def slice_test(i,T):
        for q,p,u in T:
            k=i,q,p,u
            C['range_tests']+=1
            if k not in memo:
                s=A.docs[i][p:p+u[2]+1]
                C['sliced']+=len(s)
                memo[k]=s
            s=memo[k]
            v=J.known.get((q,s))
            if v is None or norm(q,v)!=u:return False
        return True
    rebuild=Counter()
    for z,i in enumerate(P):
        J.add(rec(i),suppress)
        A.add(rec(i))
        if suppress:
            q,s=suppress
            node=A.tree.get(q)
            for c in s:
                if node is None:break
                node=node.get(c)
            if node is not None:node.pop(None,None)
        R=Join(group)
        for j in P[:z+1]:R.add(rec(j),suppress)
        masks=dict(J.masks())
        assert masks==dict(R.masks())
        rebuild.update(R.C)
        total=0
        for T,m in masks.items():
            assert T in A.reps
            total|=m
            for j in group:
                used['trials']+=1
                assert used['trials']<=500000
                test=scalar(j,T)
                assert test==slice_test(j,T)==bool(m&(1<<j))
        answers.append(total.bit_count())
    charge('lookup',C['bytes'])
    charge('slices',C['sliced'])
    charge('join',sum(J.C.values()))
    charge('rebuild',sum(rebuild.values()))
    print(name,len(group),P,answers,C,J.C,'rebuild',sum(rebuild.values()),'leaves',len(J.known),'cache',len(J.slices))
    return J
panel=dict(enumerate(docs[:64]))
H=compare('live',panel,[1,2,4,5])
compare('reverse',panel,[5,4,2,1])
compare('missing',panel,[1,2,4,5],next(k for k in H.known if len(k[1])>1))
for n in [67,105,98,62]:
    group={j:docs[j] for j in range(64,128) if len(docs[j])==n}
    compare(str(n),group,list(group)[:8])
# exactly at and immediately following every inspected stop
D=dict(panel)
for i in [1,2,4,5]:
    for w in d['forced'][i].split('\t')[0].split():
        if not w[0].isdigit():continue
        r=int(w.split(',')[4])
        for j in [r,r+1]:
            if j<len(docs[i]) and docs[i][j]!=10:
                D[len(D)]=docs[i][:j]+b'!'+docs[i][j+1:]
compare('lookahead',D,[1,2,4,5])
for s in (b'abc',docs[1][:-1]+b'a',b'\0'+docs[1][1:]):
    try:Join({0:docs[1],1:s})
    except AssertionError:pass
    else:raise AssertionError('bad registration')
print(used)

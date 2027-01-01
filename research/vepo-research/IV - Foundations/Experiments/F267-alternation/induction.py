from itertools import chain,product
from pathlib import Path
import json
reserve=10000
def fingerprint(word):
    j=len(word)+1
    used=set(word)
    smallest=next(i for i in range(1,j+1) if i not in used)
    return smallest-j,tuple(sorted(u-j for u in used if u>smallest)),tuple(u-j for u in word[-3:])

def possible(word,v):
    if v in word:return False
    def covers(a,b):return b-a in (1,3)
    if not word:return v==1
    if not any(covers(u,v) for u in word[::-2][:2]):return False
    if len(word)>=3 and not (covers(word[-3],v) or covers(word[-3],word[-2])):return False
    q=word+(v,)
    m=next(i for i in range(1,len(q)+2) if i not in q)
    return any(covers(u,m) for u in q[-3:])
states={}
stack=[()]
checks=0
def charge():
    global checks
    assert checks<reserve
    checks+=1
while stack:
    word=stack.pop()
    key=fingerprint(word)
    if key in states:continue
    states[key]=word
    for v in range(1,max(word,default=0)+4):
        charge()
        if possible(word,v):stack.append(word+(v,))
rows=sorted(states)
Path('states.json').write_text(json.dumps(rows,indent=None)+'\n')
assert len(rows)==48
choices=0
for s,done,tail in rows:
    xs={0} if not tail else {u+d for u in tail[::-2] for d in (1,3)}
    for x in xs:
        charge()
        if x<s or x in done:continue
        if len(tail)==3 and not {tail[1],x}&{tail[0]+1,tail[0]+3}:continue
        window=(*tail[-2:],x)
        occupied=set(done)|{x}
        low=s
        while low in occupied:low+=1
        if not {low-1,low-3}&set(window):continue
        target=(low-1,tuple(sorted(u-1 for u in occupied if u>low)),tuple(i-1 for i in window))
        assert target in rows and abs(x)<=4 and x%2==0
        assert target[0]>=-4
        choices+=1
print('certificate',len(rows),choices,checks)
q=(1,4,7,2,5,8,3,6,9,10)
for i,v in enumerate(q):assert possible(q[:i],v)
for i in range(len(q)-1):
    assert any(q[j]-q[i] in (1,3) for j in (i+1,i+3) if j<len(q))
print('tight',q)

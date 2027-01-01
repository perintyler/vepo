from joint import *
import itertools
data=load()
names=roster(data)
rows=[data[p] for p in names]
w=Counter()
def guard():
    assert w['pairs']+w['ops']<=120000000 and w['states']<=1000000 and w['searches']<=150
def query(first,loss):
    new=rows[:]
    for i,k in enumerate(first):
        new[i]=[(c,f+max(0,min(k,n)-loss.count(i)),max(0,n-k)) for c,f,n in rows[i]]
    q=81-sum(first)
    b=bound[:]
    for i in reversed(range(len(first))): b[i]=grow(b[i+1],new[i],0,81,w)
    w['searches']+=1
    ans=robust(new,20,V,q,2-len(loss),w,b)
    guard()
    return ans
def losslist(first):
    for n in range(3):
        for s in itertools.combinations_with_replacement(range(len(first)),n):
            if all(s.count(i)<=first[i] for i in s):yield s
def solve(first):
    result=[]
    for lost in losslist(first):
        buy=query(first,lost)
        print(first,lost,buy,flush=True)
        if buy is None:return None
        result.append([lost,buy])
    return [first,result]
if __name__=='__main__':
    bound=suffix(rows,20,81,w)
    try:
        for first in [(2,),(2,3),(2,3,3)]:
            ans=solve(first)
            if ans: print('yes',first); Path('plan.json').write_text(json.dumps(ans));break
    finally: print(w)

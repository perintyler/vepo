from run import *
from merge import robust
first=(2,3,3)
def need(s):
    v=1
    ans=[(20,V)]
    for i,x in enumerate(sorted([1+k-s.count(i) for i,k in enumerate(first)],reverse=True)):
        if x>1:
            v*=x
            ans.append((19-i,(V+v-1)//v))
    return 2-len(s),tuple(ans)
which=sorted(set(map(need,losslist(first))))
print(which)
tail=rows[3:]
bound=suffix(tail,20,73,w)
def test(subset):
    init=tuple(tuple(z for i,(j,z) in enumerate(which) if i in subset and j==f) for f in range(3))
    w['searches']+=1
    ans=robust(tail,20,V,73,2,w,bound,init)
    guard()
    print(subset,ans,flush=True)
    return ans
def find():
    allset=set(range(len(which)))
    fail=[]
    cache={}
    for mask in [sum(1<<i for i,(j,z) in enumerate(which) if j==0)]+list(range(1,1<<(len(which)-1))):
        subset={i for i in allset if mask>>i&1}
        pair=[]
        for g in [subset,allset-subset]:
            t=frozenset(g)
            if any(z<=t for z in fail):break
            if t not in cache: cache[t]=test(g)
            if not cache[t]:
                fail.append(t)
                break
            pair.append([sorted(t),cache[t]])
        else:
            result=[[s,j] for s in losslist(first) for j,(ids,_) in enumerate(pair) if which.index(need(s)) in ids]
            print('one bit',pair,result)
            Path('bit.json').write_text(json.dumps([first,result,[q for g,q in pair]]))
            return
    print('none',fail)
try: find()
finally: print(w)

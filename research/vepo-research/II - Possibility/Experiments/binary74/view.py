from attack import *
data=load()
rows=[data[p] for p in roster(data)]
w=Counter()
def check(t):
    ans=[]
    for s in combinations_with_replacement([i for i,k in enumerate(t) if k],2):
        if s[0]==s[1] and t[s[0]]<2:continue
        dp=[1]*21
        for i,k in enumerate(t):
            last=0
            z=[0]*21
            for c,f,n in rows[i]:
                v=f+max(0,min(k,n)-s.count(i))
                if v<=last:continue
                last=v
                limit(w,'price',21-c,8000000)
                for e in range(c,21):z[e]=max(z[e],v*dp[e-c])
            dp=z
        if dp[-1]<V:ans.append(s)
    return ans
if __name__=='__main__':
    for t in json.loads(Path('../feedback73/three.json').read_text())[1]:print(check(t))
    print(w)

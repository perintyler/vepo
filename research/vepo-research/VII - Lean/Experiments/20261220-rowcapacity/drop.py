from itertools import product
def row(w,t):
    r=[0]*(len(t)+1)
    for c in w[::-1]:
        p=r.copy()
        for i in range(len(t)-1,-1,-1):
            p[i]=max(p[i+1],r[i],r[i+1]+(t[i]==c))
        r=p
    return r
words=[''.join(w) for n in range(6) for w in product("abc",repeat=n)]
for t in words:
    for w in words:
        r=row(w,t)
        z=''.join(x for i,x in enumerate(t) if r[i]>r[i+1])
        if row(z,t)!=r:
            print(t,w,r,z,row(z,t))
            quit()
print("agreed",len(words)**2)

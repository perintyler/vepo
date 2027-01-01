from profiles407 import *
names,pre=assemble(sys.argv[1])
label,p=list(profiles(sys.argv[1],names))[1]
k,d,h,s=next(a for a in scopes(names,p) if a[0]==(0,6))
for x in rows(s):
    e,c=profile(d,h,x)
    if not e:continue
    tree=learn(e,c,0,Counter())
    z=sum(w*walk(tree,u)[0] for u,w in c.items())
    R={u:w for u,w in c.items() if u not in e}
    L=[sum(w for u,w in R.items() if u[i] in {v[i] for v in e}) for i in range(k[1])]
    lb=k[1]*sum(c[v] for v in e)+sum(R.values())+min(L)
    print(e,z,lb,L)
    if z>lb:
        for i,a in enumerate(L):
            if a!=min(L):continue
            for byte in sorted(set(v[i] for v in e)):
                D=[u for u in e if u[i]==byte]
                A=[u for u in R if u[i]==byte]
                print(i,byte,D,len(A),[sum(R[u] for u in A if u[j] in {v[j] for v in D}) for j in range(6)])

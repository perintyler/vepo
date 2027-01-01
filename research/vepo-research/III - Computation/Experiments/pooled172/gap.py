from pair import *
def walk(h,g,w,mult=1):
    if not w:return
    step('walk')
    h,g=sorted((h,g))
    j,a,b=choices[h,g,w]
    outs=[]
    for z,r,other in [(h,a,g),(g,b,h)]:
        p,t,c,l,B,rep=next(v for v in opts(z,w,j) if v[-1]==r)
        v=local(z,w)[0]
        if p>v:
            d=(p-v)*mass(other)*mult
            D[len(w)]+=d
            example.setdefault(len(w),(z,other,j,r,v,p,d))
        outs.append(B)
    for (x,i),(y,k) in product(*outs):
        walk(x,y,w[1:],mult*i*k)
D=Counter()
example={}
w=(0,)*6
v=pair(root,root,w)
walk(root,root,w)
print(D,example,C)
assert sum(D.values())==v[0]-82*64
# Sol's counterexample after an x and y pair of paths
h,g=(1,(1,)),(4,(4,))
print('witness',local(h,w[:2]),local(g,w[:2]),pair(h,g,w[:2]))
assert pair(h,g,w[:2])==(8,8)


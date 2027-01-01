from actual import *
a,b=json.loads(Path('cover.json').read_text())
A=unpack(a)
fixed={k for k in A if k[0] not in (0,6)}
forbidden=A-fixed
print(len(fixed),forbidden)
def transform(fixed,forbidden):
    menus=[]
    for i,r in enumerate(rows):
        m=[]
        for c,f,n in r:
            p=sum(k==i and j<n for k,j in fixed)
            unused=n-p-sum(k==i and j<n for k,j in forbidden)
            m.append((c,f+p,unused))
        menus.append(m)
    return menus
new=transform(fixed,forbidden)
ans=robust(new,20,V,81-len(fixed),2,w)
print(ans,w)

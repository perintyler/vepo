from source import paths
from thicket import shape,size
from collections import Counter
def f(t):
    _,ch=t
    if not ch:return 1,1
    row=sorted([f(k) for k in ch],key=lambda x:x[0]-x[1],reverse=True)
    w=sum(x for x,y in row)
    if row[0][0]>row[0][1]:
        return w,row[0][1]+len(row)
    if max(x for x,y in row)==1:return w+1,w+1
    return w+1,1 if len(row)>1 else 2
def sub(t):
    _,ch=t
    if ch:yield t
    for p in ch:yield from sub(p)
trees=shape(paths)
for t in trees:print(size((t,)),*f(t))
print('total',sum(f(t)[0] for t in trees),sum(f(t)[1] for t in trees))
print(Counter((len(t[1]),size((t,)),f(t)) for r in trees for t in sub(r) if f(t)[0]==f(t)[1] and len(t[1])<size((t,))-1))

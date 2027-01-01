from pathlib import Path
import ast
src=(Path(__file__).resolve().parent/'search.py').read_text()
exec(src[:src.index('results=controls')])
cost.update(direct=1800,shadow=280,messages=560431,steps=62805)
best=[ast.literal_eval(x) for x in (out/'examples.txt').read_text().splitlines()]
a,b,m=next(c for c,x,y in best if c[2]==6 and x[1]==y[1]==32768)
def inspect(a,b,m):
    raw=list(run([(a,b,m,j) for j in range(m+1)]))
    for i,(x,y) in enumerate(zip(raw,raw[1:])):
        if differs(((a,b,m),x,y)) and x[0] and y[0] and max(x[0][0],y[0][0])<len(a):
            return i,raw
def find(a,b):
    for m in range(1,7):
        ans=inspect(a,b,m)
        if ans:return m,ans
m,(k,labels)=find(a,b)
print('initial',a,b,m,k,labels)
# Keep a literal LF after the sole changing byte. With k existing LFs as fixed
# prefix, the suffix is a fixed space run followed by the final reset.
for side in range(2):
    i=0
    while i<len((a,b)[side]) and cost['direct']+m+1<=2070:
        x=(a,b)[side]
        new=x[:i]+x[i+1:]
        l,r=(a,new) if side else (new,b)
        if b'/' in l or b'/' in r: i+=1;continue
        v=inspect(l,r,m)
        if v:a,b,(k,labels)=l,r,v
        else:i+=1
print('reduced',a,b,m,k,labels)
print('bytes',pair(a,b,m,k),pair(a,b,m,k+1))
ol=list(run([(a,b,m,j) for j in range(m+1)],True))
print('guard',ol)
assert all(x[1] and x[2]==y[2] for x,y in zip(ol,labels))
print('cost',cost)


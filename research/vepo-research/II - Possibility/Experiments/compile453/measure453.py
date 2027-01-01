from spelling_roots import *
from compile448 import Dictionary,Work,acquire,sys
from priority451 import size
(a,_),(b,B)=acquire(sys.argv[1])
L=Work()
W=Work()
out=[]
for n in sorted(a.keys()|b.keys()):
    t=Dictionary(n,a[n],b[n],B[n],L)
    P=retain(t,W)
    out.append(size(t,P))
print(list(map(sum,zip(*out))),dict(W))

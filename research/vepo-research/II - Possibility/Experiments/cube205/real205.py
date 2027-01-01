from cube205 import *
import ast
from pathlib import Path
folder=Path(__file__).parent.parent
truth={'021':818183314416305715712}
for l in (folder/'median198'/'second.log').read_text().splitlines():
    if l[0].isdigit():truth[l[:3]]=ast.literal_eval(l.split(') (')[0][4:]+')')[4]
for t,p,rr in inputs():
    w=W.copy()
    n,r,k,u,a,b,c=cube(p)
    assert a<=b<=truth[t]<=u and c<=u
    print(t,n,r,k,*[round((u-i)/n,5)for i in (a,b,c,truth[t])],u-b<=r*n,dict(W-w))
print(W)
from modules202 import spec,files
from atomic_groups import Groups
p=Groups.compile(*files(spec(225,2,False)[0])).pred
n,r,k,u,a,b,c=cube(p)
print('bridge',r,(u-b)/n,u-b<=r*n,W)

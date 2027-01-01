from choose196 import *
for n in (17,32):
    u=(1<<n)-1
    for name,g in [('fence',{1<<i:((1<<(i-1))|(1<<(i+1)))&u if i%2 else 0 for i in range(n)}),('star',{1<<i:int(i>0) for i in range(n)}),('chain',{1<<i:(1<<i)-1 for i in range(n)}),('empty',{1<<i:0 for i in range(n)})]:
        for rev in (False,True):
            p=inverse(g) if rev else g
            if name=='fence':
                maxbranch=max((sum(list(parts(p,h))[:-1]).bit_count() for h in p))
                print('fence detachable',n,rev,maxbranch,flush=True)
                assert maxbranch==(int(n%2==0 or rev))
            try:
                score,hist,f,stats=auto(p)
                print(name,n,rev,score,stats,sum(hist.values()),max(hist),flush=True)
                if not rev:base=hist
                elif base is not None:assert base==hist
            except OverflowError as ex:print('cap',name,n,rev,ex);base=None
import re
s=sum(int(re.search(r", (\d+)\)",l)[1]) for l in (Path(__file__).parent.parent/'square194'/'first.log').read_text().splitlines() if l[4:11]=='False (' )
print(s,W)

from sum481 import *
from sample482 import local,saved
W,A=Work(),Work()
names,data0,fixed,C,ts=lazydata(sys.argv[1],W)
for n,t in ts.items():
    M=make(t,C,W)
    r=local(M,A,2)
    if r[0][0]>r[2][0]:
        print(n,M.optional.bit_count(),[v[0] for v in r],len(saved[n]),sum(z.bit_count()==1 for z in saved[n]),len(retain(M,Work())),flush=True)
print(dict(W),dict(A))

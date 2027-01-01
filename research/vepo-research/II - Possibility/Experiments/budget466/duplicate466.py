from repeat466 import *
# On bit zero only the proposed position suffices, on bit one a new competitor wins.
L=Work()
selected={0:0,1:6}
before={0}
observed=before.copy()
for ref in [{0:4,1:-1},{0:5,1:-3}]:
    q=difference(selected,ref)
    q[0]-=1
    x=witness([q],1,0,L)
    assert x==1 and x not in before
    print("already found within pass",x in observed)
    observed.add(x)
assert observed=={0,1}

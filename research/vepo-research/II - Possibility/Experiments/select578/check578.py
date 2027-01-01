from fixed577 import *
H,tab=tables()[0]
w=Work()
for remove in [set(),{408,409}]:
    T={s:(d,m&~sum(1<<j for j in remove)) for s,(d,m) in tab.items()}
    print(remove,solve(T,2,9,w))
print(dict(w))

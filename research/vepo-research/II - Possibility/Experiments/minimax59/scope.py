from run import *
base=drop(keys)
print('base sum',sum(min(cs[b.bit_length()-1] for b in bits(base[p])) for p,cs in costs.items()))
d,W=plan(set(),set())
B={p:m&base[p] for p,m in d.items()}
assert all(B.values())
safe=B.copy()
for k in sorted(keys):
    p,b=k
    safe[p]|=b
    if not valid(safe,boxes): safe[p]^=b
print('base',size(B),price(B,costs),'safe',len(need(safe)),len(need(d)-need(safe)))
for p in sorted(set(p for p,b in keys)):
    c=price({p:B[p]},costs)
    print(p,B[p].bit_count(),c,len(list(bits(base[p]))),sorted(costs[p][b.bit_length()-1]-c for b in bits(safe[p]&~B[p])))

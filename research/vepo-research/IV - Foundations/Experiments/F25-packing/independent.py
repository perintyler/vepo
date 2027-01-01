from itertools import product
from packing import pack

used=0
def charge():
    global used
    if used==30000:
        raise RuntimeError("cap")
    used+=1


def verify(rows,t):
    charge()
    assert len({w for row in rows for w in row})==sum(map(len,rows))
    for row in rows:
        assert all(0<=word<1<<t for word in row)
        for h in range(t):
            for prefix in set(word>>(h+1) for word in row):
                local=[word>>h&1 for word in row if word>>(h+1)==prefix]
                if 1 in local and local.count(0)>1:
                    return False
    return True


# Independent leaf-coloring search at depth three, two colors plus unused.
feasible=set()
for word in product(range(3),repeat=8):
    charge()
    x=tuple(tuple(i for i,c in enumerate(word) if c==color) for color in (1,2))
    if verify(x,3):
        feasible.add(tuple(map(len,x)))
for a,b in product(range(1,9),repeat=2):
    ans=pack((a,b),3,charge=charge)
    assert (ans is not None)==((a,b) in feasible)
    if ans:
        assert verify(ans,3)
for t,x,expected in [(5,(6,5,5,5,4),True),(5,(5,)*5,False),(6,(6,)*5+(5,)*6,False),
                     (6,(7,)+(6,)*4+(5,)*5+(4,3,1),True)]:
    ans=pack(x,t,charge=charge)
    assert (ans is not None)==expected
    if ans:
        assert tuple(map(len,ans))==x and verify(ans,t)
    print(t,x,expected)
print("charged",used)

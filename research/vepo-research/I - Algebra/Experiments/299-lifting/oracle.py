from lifting import recover
from pilot import trees
from canopy import combined
def tips(t,p=b'r'):
    if not t[1]:yield p
    for i,ch in enumerate(t[1]):
        yield from tips(ch,p+b'/'+str(i).encode())
cases=total=0
for n in range(1,9):
    for t in trees(n):
        names=list(tips(t))
        d=recover(names)
        cases+=1
        total+=len(d)
        assert tuple(d)==combined(names,3)
    print(n,cases,total)

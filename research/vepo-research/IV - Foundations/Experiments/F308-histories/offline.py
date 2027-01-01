from itertools import product,combinations
from math import comb, prod
from fractions import Fraction as F
from batch_learning import learn
from random import Random

used = 0
def reserve(count):
    global used
    assert used + count <= 1800000
    used += count

h=36
p,q=F(1,3),F(1,2)
delta=F(1,4)
def mass(i,p):
    return comb(h,i)*p**i*(1-p)**(h-i)

for mode in ("independent","joint"):
    bad=mistake=total=F(0)
    for i,j in product(range(h+1),repeat=2):
        reserve(h+10)
        # With one observed bit only the column counts matter, even in joint mode.
        rows=tuple(int(t<i)+2*int(t<j) for t in range(h))
        out=learn(("any",0,1),2,rows,1,model=mode,delta=delta,limit=5)
        w=mass(i,p)*mass(j,q)
        actual=(p,q)[out.batch.selected[0]]
        total+=w
        mistake+=w*(actual<q)
        bad+=w*(actual<out.chosen_lower or q>out.optimum_upper)
    assert total==1 and bad<=delta and mistake>bad
    print(mode,"miss",float(mistake),"noncoverage",float(bad))
h=100
total=bad=F(0)
for i in range(h+1):
    reserve(h+10)
    out=learn(("all",0,1,2),3,(1,)*i+(6,)*(h-i),1,model="joint",delta=delta)
    w=mass(i,p)
    total+=w
    actual=(1-p,p,p)[out.batch.selected[0]]
    bad+=w*(actual<out.chosen_lower or 1-p>out.optimum_upper)
assert total==1 and bad<=delta
print("dependent joint noncoverage",float(bad))

rng=Random(308)
for _ in range(40):
    rows=tuple(rng.randrange(16) for _ in range(15))
    wins=tuple(rng.sample(range(1,16),5))
    def pred(x):
        return any(x&y==y for y in wins)
    for b in range(5):
        reserve(20+comb(4,b)*(1+16*len(rows)))
        out=learn((wins,0,1,2,3),4,rows,b,model="joint",limit=10)
        def oracle(L):
            m=sum(1<<i for i in L)
            vals=[{pred(y) for y in range(16) if (x^y)&m==0} for x in rows]
            return F(vals.count({True}),15),F(vals.count({False}),15)
        tab={u:oracle(u) for u in combinations(range(4),b)}
        assert tab[out.batch.selected]==(out.batch.forced_true,out.batch.forced_false)
        assert max(map(sum,tab.values()))==out.batch.probability
        assert 0<=out.chosen_lower<=out.optimum_upper<=1
print("200 completion panels passed")
rows=(3,)*360+(4,)*280+(0,)*152+tuple(range(8))
for mode in ("joint","independent"):
    reserve(850)
    out=learn(("any",0,1,2),3,rows,2,model=mode,limit=10)
    print(mode,out.batch.selected,float(out.chosen_lower),float(out.optimum_upper))
print("units",used)


from fractions import Fraction as F
from itertools import product
remaining=100000
for sizes in [(2,2),(1,1,2),(1,3),(1,1,1,1),(3,1,1),(2,2,1)]:
    T=sum(sizes)
    mass=[s for s in sizes for _ in range(s)]
    peak=F()
    for b in range(1,T):
        if (b+1)*T**b>remaining:raise ValueError('preflight')
        remaining-=(b+1)*T**b
        scores=[F(T-s,T)**b for s in mass]
        target=sum(scores)/T
        guesses=[sum(xs)/b for xs in product(scores,repeat=b)]
        assert sum(guesses)==target*len(guesses)
        var=sum((x-target)**2 for x in guesses)/len(guesses)
        assert var<=F(b*max(sizes)**2,4*T*T)
        peak=max(peak,F(sum(abs(x-target)>target/4 for x in guesses),len(guesses)))
    print(sizes,float(peak))
print(100000-remaining)

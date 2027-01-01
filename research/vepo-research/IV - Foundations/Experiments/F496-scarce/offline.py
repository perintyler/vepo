from math import comb
from fractions import Fraction as F
used=0
def charge(n):
    global used
    assert used+n<=750000
    used+=n

def screen(m,x,R):
    charge(m+1)
    q=(1+x)/2
    return sum(comb(m,i)*q**i*(1-q)**(m-i) for i in range(m+1) if abs(2*i-m)<=m*R/2)

def component(m,s,R,terms):
    # Disjoint blocks. The products for powers i,j share the first min(i,j) blocks.
    b=max(terms)
    r=m//b
    v=(s*s+(1-s*s)/r)/R**2
    t=s/R
    charge(len(terms)**2+len(terms))
    mu=sum(c*t**i for i,c in terms.items())
    second=sum(c*d*v**min(i,j)*t**abs(i-j) for i,c in terms.items() for j,d in terms.items())
    assert second>=mu**2
    return mu,second

def probe(m,x,R,b):
    terms={j:(-1)**j*comb(b,j) for j in range(b+1)}
    even={i:t for i,t in terms.items() if not i%2}
    odd={i:t for i,t in terms.items() if i%2}
    screen_prob=screen(m,x,R)
    assert screen_prob==screen(m,-x,R)
    e,v=component(m,x,R,even)
    assert (e,v)==component(m,-x,R,even)
    o,w=component(m,x,R,odd)
    correct=screen_prob*(e+o)
    assert correct==screen_prob*(1-x/R)**b
    wrong=screen_prob*e+screen(m,x,R/2)*o
    print(2*m,b,float(x),round(float(correct),6),round(float(wrong),6),round(float(screen_prob*(v+w)),6))
    return abs(correct-wrong)
for b in (2,4,6):
    assert max(probe(64,F(i,8),F(1,2),b) for i in range(9))>F(1,10)
print('charged incl replay',2*used)

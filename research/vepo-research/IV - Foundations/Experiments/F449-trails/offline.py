from itertools import product
from collections import Counter
units=0
def charge(n):
    global units
    assert units+n<=750000
    units+=n

def check(E):
    n=max(max(e) for e in E)+1
    m=len(E)
    def sums(bits):
        degree=[0]*n
        for (x,y),(a,b) in zip(E,bits):
            degree[x]+=a
            degree[y]+=b
        return tuple(degree)
    even=[]
    for subset in product(range(2),repeat=m):
        charge(m)
        deg=sums([(v,v) for v in subset])
        if all(a%2==0 for a in deg):
            even.append((subset,max(deg)==2))
    frequencies=Counter()
    factors=Counter()
    for x in product(range(2),repeat=2*m):
        charge(2*m)
        bits=list(zip(x[::2],x[1::2]))
        label=(sums(bits),tuple(a^b for a,b in bits))
        frequencies[label]+=1
    for flags in product(range(2),repeat=m):
        # Select a direct edge on even labels, one of the two subdivided
        # edges at an odd label. Tally degrees on original vertices.
        for choices in product(range(2),repeat=m):
            charge(m)
            used=[0]*n
            for (x,y),flag,c in zip(E,flags,choices):
                if flag:
                    used[(x,y)[c]]+=1
                elif c:
                    used[x]+=1
                    used[y]+=1
            factors[tuple(used),flags]+=1
    assert factors==frequencies
    hidden=0
    for x in product(range(2),repeat=2*m):
        charge(len(even)+m)
        bits=list(zip(x[::2],x[1::2]))
        label=(sums(bits),tuple(a^b for a,b in bits))
        valid=[]
        for subset,simple in even:
            altered=[(a^c,b^c) for c,(a,b) in zip(subset,bits)]
            if sums(altered)==label[0]:
                valid.append(simple)
        assert len(valid)==frequencies[label]
        hidden+=int(len(valid)>1 and not any(valid))
    print(E,len(even),sorted(Counter(frequencies.values()).items()),'hidden',hidden)
    return hidden
assert not check([(0,1),(1,2),(2,3),(3,0)])
assert not check([(0,1),(0,2),(0,3),(1,2),(1,3),(2,3)])
assert check([(0,1),(1,2),(2,0),(0,3),(3,4),(4,0)])>0
print('charged incl replay',2*units)

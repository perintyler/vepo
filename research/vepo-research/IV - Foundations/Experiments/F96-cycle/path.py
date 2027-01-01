from itertools import product
used=0
def reserve(n):
    global used
    if used+n>95000: raise ValueError(('guard',used,n))
    used+=n
def oracle(n):
    return sum(2**sum(len(r)//2 for r in ''.join(s).split('0')) for s in product('01',repeat=n))
def canon(matrix):
    a,b,c=matrix
    return min((min(a,b),max(a,b),c),
               (min(swap(a),swap(b)),max(swap(a),swap(b)),swap(c)))
def swap(col): return col[1],col[0],col[2]
def nextstates(T):
    reserve(8)
    pairs=set()
    for bits in product(range(2),repeat=3):
        x,y=(sum(T[a][b] for a in range(3) if bits[a]==b) for b in range(2))
        pairs.add((x,y))
    m=sum(T[2])
    choices=[(x,y,m) for x,y in pairs if not any(a>=x and b>=y and (a,b)!=(x,y) for a,b in pairs)]
    reserve(len(choices)**3)
    for cols in product(choices,repeat=3):
        yield canon(cols)
def dominates(A,B):
    return all(a>=b for c,d in zip(A,B) for a,b in zip(c,d))
states={((0,0,1),)*3}
for n in range(1,10):
    new=set()
    for T in states:
        new.update(nextstates(T))
    front=[]
    for A in sorted(new,reverse=True):
        reserve(len(front))
        if not any(dominates(B,A) for B in front):
            front.append(A)
    states=front
    reserve(2**n)
    print(n,len(new),len(front),max(sum(T[2]) for T in states),oracle(n),used)

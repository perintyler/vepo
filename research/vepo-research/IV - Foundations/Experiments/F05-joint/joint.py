"""Direct finite composition, byte and literal models. Python 3.13 -B."""
from itertools import product
from math import comb
from fractions import Fraction

cells = 0
def rank(rows):
    pivots = {}
    for row in rows:
        v = list(map(Fraction,row))
        while any(v):
            j = next(i for i,x in enumerate(v) if x)
            if j not in pivots:
                pivots[j] = [x/v[j] for x in v]
                break
            v = [x-v[j]*y for x,y in zip(v,pivots[j])]
    return len(pivots)

def literal(m,k):
    global cells
    domain = list(product(range(m),repeat=2*k))
    top = 0
    for i,x in enumerate(domain):
        for j,y in enumerate(reversed(domain)):
            # Run and adjacent endpoints, with separators between probe pairs.
            text = b'1'.join(b'0'*y[t]+b'0'*x[t]+b'1'+b'0'*x[t+1]+b'0'*y[t+1]
                              for t in range(0,2*k,2))
            value = int(b'0'*m not in text)
            assert value == int(all(a+b < m for a,b in zip(x,y)))
            if i>=j:
                assert value==int(i==j)
            top += value * (-1)**sum(v.bit_count() for v in x+y)
            cells += 1
    assert top==(m//2)**(2*k)
    print('m k rank top degree',m,k,len(domain),top,4*k*(m.bit_length()-1))

def history():
    # One tracked coordinate, a unique nearest common ancestor in every case.
    parents = {'G':(), 'A':('G',), 'B':('G',), 'C':('A',)}
    value = dict(G=0,A=1,B=1,C=0)
    def ancestors(s):
        return {s}.union(*(ancestors(t) for t in parents[s]))
    def join(left,right,name):
        shared = ancestors(left)&ancestors(right)
        base, = [x for x in shared if not any(x!=z and x in ancestors(z) for z in shared)]
        a,b = value[left],value[right]
        assert a==b or value[base] in (a,b)
        value[name] = b if value[base]==a else a
        parents[name]=(left,right)
        return value[name]
    H = [[value[s],join(s,'C',s+'C')] for s in 'AB']
    join('A','B','AB')
    sides = [join('AB','C','left'),join('A','BC','right')]
    assert sides==[0,1] and H==[[1,0],[1,1]]
    def mixed(M):
        return M[0][0]+M[1][1]-M[0][1]-M[1][0]
    assert mixed([[1,0],[1,0]])==0
    assert rank([[v[0]] for v in H])==1 and rank(H)==2 and mixed(H)==1
    print("histories",H,"regroup",sides,"mixed",mixed(H))
    # Literal 00 at one boundary. Gate PASS by successful observation of value 1.
    L = [[int('00' not in ('0'*x+'0'*y)) for y in range(2)] for x in range(2)]
    ij = list(product(range(2),repeat=2))
    independent = [[H[i][a]*L[j][b] for a,b in ij] for i,j in ij]
    shared = [[H[i][a]*L[j][a] for a in range(2)] for i,j in ij]
    ranks = rank(independent),rank(shared)
    assert ranks==(4,2)
    print("independent and synchronized ranks",ranks)
    acquired = []
    for failures in product(range(2), repeat=2):
        replies = tuple(None if f else b'1' for f in failures)
        actual = tuple(None if x is None else int(x) for x in replies)
        duplicate = (actual[0],actual[0])
        acquired.append(actual!=duplicate)
    assert sum(acquired)==2
    print("coupled fault schedules",len(acquired),"false reuse mismatches",sum(acquired))

def extremal(p,q,d):
    global cells
    # Match largest left monomials first using smallest remaining right supports.
    a = sorted(range(1<<p),key=int.bit_count,reverse=True)
    b = sorted(range(1<<q),key=int.bit_count,reverse=True)
    edges = []
    for x in a:
        if b and x.bit_count()+b[-1].bit_count()<=d:
            edges.append((x,b.pop()))
    M = [[sum((x&u)==x and (y&v)==y for x,y in edges)
          for v in range(1<<q)] for u in range(1<<p)]
    cells += 1<<(p+q)
    cut = min(sum(comb(p,i) for i in range(j))+
              sum(comb(q,i) for i in range(d-j+1)) for j in range(d+2))
    assert rank(M)==len(edges)==cut

history()
for m,k in product([2,4],repeat=2):
    if k==2:
        literal(m,1)
        literal(m,2)
cases = 0
for p,q in product(range(4),repeat=2):
    for d in range(p+q+1):
        extremal(p,q,d)
        cases += 1
print("extremal cases",cases,"literal and extremal cells",cells)
assert cells+100 < 100000

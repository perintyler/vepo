from itertools import product,combinations_with_replacement
from collections import defaultdict


def build(cnf):
    source,target=[],[]
    literals=defaultdict(list)
    used=set()
    def block(size):
        first=len(source)
        word=list(range(len(target),len(target)+size))
        target.extend(word)
        source.extend(word*2)
        return first
    def guard(p):
        assert p not in used and p+1 not in used
        used.update((p,p+1))
        assert source[p+1]==source[p]+1
        return p,p+1
    for j,row in enumerate(cnf):
        for k,x in enumerate(row):
            literals[abs(x)].append((x<0,j,k))
    occurrence={}
    for group in literals.values():
        n=2*len(group)
        index=block(n)
        for i,(negative,j,k) in enumerate(sorted(group)):
            occurrence[j,k]=guard(index+2*i+n*negative)
    tests=[]
    for j in range(len(cnf)):
        left,right=block(3),block(3)
        for k,start in enumerate([left,left+5,right+4]):
            tests.append((occurrence[j,k],guard(start)))
    assert sorted(source[i] for i in used)==target
    return source,target,tests


def oracle(cnf):
    s,t,tests=build(cnf)
    active=set()
    total=misses=0
    def search(word,start):
        nonlocal total,misses
        if len(word)==len(t):
            active.update(word)
            total+=1
            selected=set(word)
            misses+=not any(set(a+b)<=selected for a,b in tests)
            return
        for i in range(start,len(s)):
            if s[i]==t[len(word)]:
                search(word+[i],i+1)
    search([],0)
    assert len(active)==len(s)
    return total,misses


def sat(cnf):
    return any(all(any((x>0)==assignment[abs(x)-1] for x in row) for row in cnf)
               for assignment in product([True,False],repeat=2))


cases=[]
for signs in product([-1,1],repeat=3):
    cases.append([signs])
    cases.append([[signs[0]]*3,[signs[1]]*3])
cases.extend([[[1,2,-2]],[[1,-1,2]]])
unique={str(f):f for f in cases}
total=hits=0
for f in unique.values():
    n,u=oracle(f)
    assert sat(f)==bool(u)
    total+=n
    hits+=u
    print(f,n,u)
print('formulas',len(unique),'embeddings',total,'uncovered',hits)

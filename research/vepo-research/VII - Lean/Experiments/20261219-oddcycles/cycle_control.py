"""Pin-only proof policy, direct optimization over all remaining bit orders."""
from functools import cache
from itertools import product
from difflib import SequenceMatcher

def source(x,y):
    def site(i,b):
        return ([f"pub fn inc{i}() {{}}\n","// mark\n","// mark\n"]
                if b else [f"// old{i}\n"])
    return site(0,x)+["// gap\n"]+site(1,y)

def distance(a,b):
    prev = list(range(len(b)+1))
    for i,x in enumerate(a):
        row = [i+1]
        for j,y in enumerate(b):
            row.append(prev[j] if x==y else 1+min(row[-1],prev[j+1]))
        prev = row
    return prev[-1]

def local():
    ops = SequenceMatcher(None,source(0,0),source(1,1)).get_opcodes()
    assert ops == [("replace",0,1,0,3),("equal",1,2,3,4),("replace",2,3,4,7)]
    prices = {(x,y):distance(source(x,y),["// mark\n"]*2) for x,y in product(range(2),repeat=2)}
    assert list(prices.values())==[5,3,3,5]
    print("alignments",prices,"opcodes",ops)

def run(lengths):
    edges = []
    base = 0
    for n in lengths:
        edges += [(base+i,base+(i+1)%n) for i in range(n)]
        base += n
    n = base
    bit = lambda x,i: x>>i&1
    credit = lambda s,x: sum(bit(s,i) and bit(s,j) and bit(x,i)==bit(x,j) for i,j in edges)
    allbits = (1<<n)-1
    opt = min(credit(allbits,x) for x in range(1<<n))
    winners = [x for x in range(1<<n) if credit(allbits,x)==opt]
    assert opt==sum(m%2 for m in lengths)

    @cache
    def leaves(s,x):
        if credit(s,x)>=opt:
            return 1
        return min(leaves(s|(1<<i),x)+leaves(s|(1<<i),x|(1<<i))
                   for i in range(n) if not bit(s,i))

    expected = 1
    for m in lengths:
        if m%2:
            expected *= 2*m
    assert leaves(0,0)==expected
    assert len(winners)==expected*2**sum(m%2==0 for m in lengths)
    print(lengths,3*n+2*opt,len(winners),expected,leaves.cache_info().currsize)
    if lengths==(5,):
        # One equal edge pinned but no optimum extending these pins.
        assert credit(21,4)==1 and not any(x&21==4 for x in winners)
    return leaves.cache_info().currsize

if __name__=="__main__":
    local()
    total = sum(run(z) for z in [(3,),(4,),(5,),(6,),(7,),(3,3),(3,4),(3,5),(3,3,3)])
    assert total<50000
    print("pin states",total)

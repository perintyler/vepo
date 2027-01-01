"""One demanded entry may need k−1 queries."""
from historycorpusqueries_criterion_control import separate,product


def run(where,build=False):
    total=0
    for n in range(11):
        rows=[tuple(x==i+1 for i in range(n)) for x in range(n+1)]
        ts=[(i,i==0) for i in range(n+1)]
        for mask in product([0,1],repeat=n):
            qs=[i for i,b in enumerate(mask) if b]
            assert separate(ts,rows,qs)==(len(qs)==n)
            total+=1
    print(total,"one-demand sharpness tests")

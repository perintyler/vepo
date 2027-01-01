from itertools import product
from orbit_plan import distinguish, minimize


def generate(n,k,sets):
    tags=n*(k-1)
    degree=2*k*n+3*tags
    def operation(bits,tag=None):
        p=list(range(degree))
        for b in bits:
            i=2*b
            p[i],p[i+1]=i+1,i
        if tag is not None:
            i=2*k*n+3*tag
            p[i:i+3]=i+1,i+2,i
        return tuple(p)
    required=[operation([i*k+j,i*k+j+1], i*(k-1)+j)
              for i in range(n) for j in range(k-1)]
    optional=[operation([i*k for i in range(n) if s>>i&1]) for s in sets]
    return degree,required,optional


def check():
    trials=0
    for k,q in [(1,2),(2,2),(2,3),(3,2)]:
        for sets in [(1,2,3),(1,2,2),(3,3,0)]:
            d,r,o=generate(2,k,sets)
            allgens=r+o
            for mask in range(8):
                trial=r+[g for j,g in enumerate(o) if mask>>j&1]
                cover=0
                for j,s in enumerate(sets):
                    if mask>>j&1:
                        cover|=s
                assert (distinguish(d,q,k,allgens,trial) is None)==(cover==3)
                trials+=1
            for j in range(len(r)):
                assert distinguish(d,q,k,allgens,allgens[:j]+allgens[j+1:]) is not None
                trials+=1
    print('cover tests',trials)
    # At width one each selected cycle is transitive on its own support.
    def rotate(n,k):
        return tuple((j+i)%n for i in range(n) for j in [k])
    n=101
    candidates=[rotate(n,k) for k in range(1,101)]
    kept=minimize(n= n,q=2,k=1,generators=candidates)
    assert len(kept)==1
    print('rotations',len(candidates),'retained',kept)


if __name__=='__main__':
    check()

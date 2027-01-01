"""Compare partitions induced by depths 1, 2 and 3 on closed graphs."""
from itertools import permutations
from historyclosed_detect_control import graphs,emit,answer


def run(where,build=False):
    keys=[(x,y,l) for l in range(1,4) for x,y in permutations(range(4),2)]
    qs=list(emit(where,keys))
    images=[set() for _ in range(3)]
    for g in graphs(4):
        sig=tuple(answer(g+ext,[x,100])[1] for (x,y,l),ext in zip(keys,qs,strict=True))
        for i,s in enumerate(images):
            s.add(sig[:12*(i+1)])
    counts=list(map(len,images))
    assert counts==[1,64,543]
    print("raw equivalence classes at depths 1 to 3",counts)

"""Find the first separating weight ceiling for a singleton swap."""
from historycapacitypositive_singleton_control import fits,product


def run(where,build=False):
    for m in range(9):
        tests=[]
        for b in range(m+3):
            tests.append(all(not fits(c,[0]) or fits(c,[1])
                      for c in product(range(3),range(m,m+3),product(range(b+1),repeat=2))))
        assert tests==[True]*(m+1)+[False]*2
    print("nine weight ceiling thresholds")

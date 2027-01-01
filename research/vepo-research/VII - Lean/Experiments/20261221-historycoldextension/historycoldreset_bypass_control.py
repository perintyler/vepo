"""Test all one-resident policies with two labels and three-step bypass extensions."""
from historycoldreset_labels_control import product,assignment,valid


def run(where,build=False):
    count=0
    for d in range(3):
        for t in product([(0,False),(1,False),(0,True),(None,False)],repeat=2):
            for labels in product(range(2),repeat=3):
                _,g=assignment(t,d,labels)
                for u in product([None,0,1],repeat=2):
                    if valid(t,d,g,u):
                        for extra in product([(0,False),(1,False),(None,False)],repeat=3):
                            assert valid(extra,d,g,u)
                            count+=1
    print(count,"bypass additions at fixed policies")

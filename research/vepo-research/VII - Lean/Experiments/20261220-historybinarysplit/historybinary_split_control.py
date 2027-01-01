"""The same numerical bound need not work after lifting binary images."""
from itertools import combinations_with_replacement
from math import lcm
from historyinterface_cap_control import project,profile
from historybinary_controls import execute
from ast import literal_eval


def run(where,build=False):
    seq=literal_eval(" ".join(execute(where,"#eval (List.range 13).map common")))
    assert seq==[lcm(*range(1,k+1)) for k in range(13)]
    count=0
    for n in range(2,13):
        for w in combinations_with_replacement(range(4),n):
            if len(set(w))<2:
                continue
            splits=[sum(profile([int(x==i) for x in w])) for i in set(w)]
            d=sum(profile(w))
            assert lcm(*splits)==d and seq[max(splits)]%d==0
            count+=1
    w=[0]*3+[1]*5+[2]*22
    assert max(map(sum,project([w],2)))==15
    assert sum(profile(w))==30
    print(count,"mixed profiles, binary bound 15 versus full 30 in the extra example")

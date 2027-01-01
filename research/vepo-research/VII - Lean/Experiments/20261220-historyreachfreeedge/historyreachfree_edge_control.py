"""Price one gives the exact arc relation on distinct exposed sites."""
from historyreachfree_search_control import graphs,answer,permutations


def run(where,build=False):
    count=0
    for g in graphs(4):
        for x,y in permutations(range(4),2):
            assert ((x,y) in g)==(answer(g,[x,y])==(1,y))
            count+=1
    print(count,"direct edge equivalences")

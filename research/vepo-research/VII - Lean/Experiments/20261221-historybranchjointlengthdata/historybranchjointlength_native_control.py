"""Rank-projected direct minima by multiset enumeration."""
from historybranchraw_native_control import project
from historybranchjoint_one_control import bags
from historybranchjoint_word_control import joint,probes


def run(where,build=False):
    order,gs=project()
    expected={1<<i:sorted(w) for n,i,w in probes(where,3) if n==3}
    count=0
    for w in bags(3,7):
        mapped=[order[x] for x in w]
        row=[joint(h,mapped) for h in gs]
        for s,probe in expected.items():
            assert (row.count(row[s])==1)==(list(w)==probe)
        count+=1
    print(count,"projected multisets through length seven")

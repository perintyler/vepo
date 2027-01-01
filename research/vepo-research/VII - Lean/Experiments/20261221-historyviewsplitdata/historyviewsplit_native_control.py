"""Use raw winner equality on projected graphs as the partition for all path probes."""
from historybranchraw_native_control import project
from historybranchword_word_control import view
from historyviewsplit_path_control import table


def run(where,build=False):
    order,graphs=project()
    graphs=[[e for e in g if e[0]!=order[4]] for g in graphs[:4]]
    seq=order[:4]+[5,6]
    keys=[]
    for ws in ([[3,5],[2,3,5]],[[3,5],[2,3,5],[2,5]]):
        obs=[[view(g,[seq[x] for x in w])[1] for w in ws] for g in graphs]
        keys.append([obs.index(x) for x in obs])
    assert keys==[[0,1,2,2],[0,1,2,3]]
    rows=table(where,keys)
    assert sum(b[2] and not a[2] for b,a in zip(rows[:64],rows[64:]))==8
    print("Eight ordered losses across four hit choices, modeled on projected order")

"""Check omissions under projected order, using two modeled leaves."""
from historybranchraw_native_control import project
from historybranchword_word_control import view
from historyviewprobes_suite_control import evaluate


def run(where,build=False):
    order,graphs=project()
    seq=order[:4]+[5,6]
    graphs=[[e for e in g if e[0]!=order[4]] for g in graphs[:4]]
    keys=[]
    for ws in [[],[[3,5],[2,3,5]],[[3,5],[2,3,5],[2,5]]]:
        obs=[[view(g,[seq[x] for x in w])[1] for w in ws] for g in graphs]
        keys.append([obs.index(o) for o in obs])
    assert keys==[[0]*4,[0,1,2,2],list(range(4))]
    evaluate(where,[0,1,2,3],[[],[0],[0,1],[0,1,2],[0,2,3],list(range(4))],keys,[0,1,3,7,15])

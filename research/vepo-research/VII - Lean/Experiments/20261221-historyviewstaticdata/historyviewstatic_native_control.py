"""Compare projected raw, reduced and joint partitions with static keys."""
from historybranchraw_native_control import project
from historyviewfocus_narrow_control import ranks,view
from historyviewstatic_law_control import compare


def run(where,build=False):
    order,graphs=project()
    graphs=[[e for e in g if e[0]!=order[4]] for g in graphs[:4]]
    order=order[:4]+[5,6]
    rows=[[view(g,[order[i] for i in w]) for g in graphs]
          for w in [[2,5],[3,5],[2,3,5],[2,3,5,5]]]
    menus=[[ranks(r if i==0 else [x[i] for x in r]) for r in rows] for i in range(3)]
    for i in range(3):
        for j in range(3):
            if i!=j:
                compare(menus[i],menus[j])

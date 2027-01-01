"""Check the class refinement property for projected joint and raw questions."""
from historybranchraw_native_control import project
from historyviewfiber_two_control import ranks,view,product
from historyviewfiber_near_control import refine


def run(where,build=False):
    order,graphs=project()
    for joint in [False,True]:
        keys=set()
        for d in range(1,4):
            for w in product([2,3,4,6],repeat=d):
                replies=[view(g,[order[i] for i in w]) for g in graphs]
                keys.add(ranks(replies if joint else [a[1] for a in replies]))
        print("Projected joint",joint,refine(list(keys)),"classes")

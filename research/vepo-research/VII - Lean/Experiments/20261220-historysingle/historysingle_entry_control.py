"""Masking through arbitrary small chains and the duplicate-preserving alternative."""
from itertools import combinations
from historysharp_entry_control import project
from historyboth_entry_control import schedules,view


def run(where,build=False):
    tests=0
    for edges in schedules():
        for size in range(1,6):
            for labels in combinations([0,1,5,6,7],size):
                top=view(edges+[(0,1)],labels)[0]
                dest=list(project(edges,top))
                if 0 in dest:
                    assert 1 not in top
                    tests+=1
    top=view([(0,1),(5,1)],[0,0,1,5])[0]
    assert top==[0,5]
    duplicated=[i for i in [0,0,1,5] if i in top]
    assert list(project([(5,1)],duplicated))==[0,0,1]
    print(tests,"masked cases, duplicate-preserving alternative changes the projected counts")

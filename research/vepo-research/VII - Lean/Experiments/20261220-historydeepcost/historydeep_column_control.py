"""Check strict domination of private intermediates in the concrete DAGs."""
from itertools import product
from historydeep_distance_control import fork,schedules,distances


def run(where,build=False):
    checks=0
    for graph in fork(4):
        for fresh,more in schedules(2):
            visible=[0,1]+fresh
            tab={i:distances(graph+more,i) for i in visible}
            for x,y in product(visible,repeat=2):
                for c in set(tab[x])&set(tab[y])-set(visible+[2]):
                    assert any(tab[x].get(v,100)<tab[x][c] and tab[y].get(v,100)<tab[y][c]
                               for v in [0,1])
                    checks+=1
    assert checks
    print(checks,"private common candidates dominated by an exposed vertex")

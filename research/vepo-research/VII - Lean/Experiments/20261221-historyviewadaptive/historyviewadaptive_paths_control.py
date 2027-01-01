"""Enumerate adaptive reply partitions on two bits by splitting each reachable cell."""
from functools import lru_cache
from historyviewadaptive_controls import execute
from historyviewmenus_catalog_control import ranks,product,subsets,literal_eval,model,view,adequate


def strategies(mode,graphs=None,order=None):
    if graphs is None:
        graphs,order=[model(2,i) for i in range(4)],list(range(6))
    questions=set()
    for d in range(1,7):
        for w in product([2,3,5],repeat=d):
            answers=[view(g,[order[i] for i in w]) for g in graphs]
            questions.add(ranks(answers if mode==0 else [v[mode] for v in answers]))

    @lru_cache(None)
    def solve(cell):
        outputs={(cell,)}
        for k in questions:
            groups=tuple(tuple(i for i in cell if k[i]==a) for a in sorted({k[i] for i in cell}))
            if len(groups)<2:
                continue
            for children in product(*(solve(g) for g in groups)):
                outputs.add(tuple(sorted(sum(children,()))))
        return outputs

    return {ranks([next(g for g in groups if i in g) for i in range(4)])
            for groups in solve(tuple(range(4)))}


def run(where,build=False):
    paths=literal_eval(execute(where,"#eval examplePaths")[0])
    assert paths==[[[3,5]],[[3,5]],[[3,5],[2,5]],[[3,5],[2,5]]]
    replies=[[view(model(2,x),w) for w in ws] for x,ws in enumerate(paths)]
    assert ranks(replies)==(0,0,2,3)
    print("Two short and two extended paths, only masks zero and one collide")

"""Use projected lexical winner classes as the inputs to weighted probes."""
from historybranchraw_native_control import project
from historybranchword_word_control import view
from historyviewbundle_fixed_control import decisions


def run(where,build=False):
    order,graphs=project()
    menus=[[[2,6],[3,6]],[[2,6],[3,6],[4,6]]]
    keys=[]
    for words in menus:
        rows=[[view(g,[order[x] for x in w])[1] for w in words] for g in graphs]
        keys.append([rows.index(r) for r in rows])
    assert keys==[list(range(4))*2,list(range(8))]
    ls=[[i,j] for i in range(8) for j in range(i,8)]
    rows=decisions(where,keys,[[1,2,*([1]*8)],[3,1,*([1]*8)]],ls,True)
    n=len(ls)*2
    assert sum(a and not b for a,b in zip(rows[:n],rows[n:]))==8
    print(len(rows),"modeled cut tests, eight losses from separating projected aliases")

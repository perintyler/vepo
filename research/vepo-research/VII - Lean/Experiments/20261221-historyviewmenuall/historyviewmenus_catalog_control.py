"""Enumerate finite word partitions and compare all samples to the Lean selector."""
from historyviewmenus_controls import execute
from historyviewsample_represent_control import adequate,product,subsets,literal_eval
from historybranchword_word_control import model,view


def ranks(values):
    return tuple(values.index(x) for x in values)


def partitions(graphs,order,joint):
    words=set()
    for d in range(1,7):
        for w in product([2,3,5],repeat=d):
            answers=[view(g,[order[i] for i in w]) for g in graphs]
            words.add(ranks(answers if joint else [v[1] for v in answers]))
    menus={(0,)*4}
    for key in words:
        menus |= {ranks(list(zip(old,key))) for old in menus}
    assert (0,1,2,3) in menus
    return menus


def table(where,rev,joint):
    code=f"""#eval do
  for m in [:16] do
    IO.println (catalog {str(rev).lower()} {str(joint).lower()} m)
"""
    rows=list(map(literal_eval,execute(where,code)))
    assert len(rows)==16
    return rows


def check(where,rev,joint,graphs=None,order=None):
    if graphs is None:
        graphs,order=[model(2,i) for i in range(4)],list(range(6))
    menus=partitions(graphs,order,joint)
    ident=tuple(range(4))
    rows=table(where,rev,joint)
    for m,chosen in enumerate(rows):
        valid=[p for p in menus if all(p.count(p[x])==1 for x in ident if m>>x&1)]
        assert ident in valid and len(set(chosen))==len(chosen)
        for xs in subsets(4):
            accept=all(adequate(xs,ident,p,m) if rev else adequate(xs,p,ident,m) for p in valid)
            assert accept==(set(chosen)<=set(xs)),(rev,joint,m,chosen,xs,valid)
    print("Reverse",rev,"joint",joint,len(menus),"menu partitions, 256 decisions")
    return rows


def run(where,build=False):
    assert table(where,False,True)[0]==[]
    assert table(where,False,False)[15]==list(range(4))
    assert table(where,True,True)[1]==[0]
    assert table(where,False,True)[1]==[0,1,2,3]
    print("Zero, one and four permitted masks")

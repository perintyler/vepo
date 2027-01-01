"""Compare emitted probes with a direct reference implementation."""
from ast import literal_eval
from itertools import product
from historyreference_controls import execute


def family(ids):
    for picks in product(*[[None]+ids[i+2:] for i in range(len(ids))]):
        yield list(zip(ids,ids[1:]))+[(x,y) for x,y in zip(ids,picks) if y is not None]


def certs(where,ids,graphs):
    mandatory=list(zip(ids,ids[1:]))
    src="""def trial (ids : List Nat) (arcs : List (Nat × Nat)) : IO Unit := do
  let F := fun i => ids[i]?.getD 999
  let P := fun x => (arcs.find? (fun p => p.1==x)).map Prod.snd
  IO.println (HistoryReference.certificate F P ids.length)
#eval do
""" + "".join(f"  trial {ids} {[e for e in g if e not in mandatory]}\n" for g in graphs)
    plans=list(map(literal_eval,execute(where,src)))
    for g,plan in zip(graphs,plans,strict=True):
        extra=dict(e for e in g if e not in mandatory)
        expected=[]
        def ask(x,y,plus=0):
            expected.append(((x,y),2+int(x<y)+plus))
        for i,x in enumerate(ids[:-2]):
            if x in extra:
                ask(x,extra[x])
                continue
            for j in range(i+2,len(ids),2):
                if j+1==len(ids):
                    ask(x,ids[j])
                elif extra.get(ids[i+1])==ids[j+1]:
                    ask(x,ids[j])
                    ask(x,ids[j+1])
                else:
                    ask(x,ids[j+1],1)
        assert expected==plan
    return plans


def run(where,build=False):
    ids=[5,3,9,2,11,7]
    plans=certs(where,ids,list(family(ids)))
    assert len(plans)==120 and {q[1] for p in plans for q in p}=={2,3,4}
    print(len(plans),"reference plans matched")

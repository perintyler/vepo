"""Rescore every accumulated prefix with full and partial writes."""
from ast import literal_eval
from keeptrial_controls import execute
from forkplan_retry_control import inspect
from ranked_shape_control import graph, answer


pre="""def play (ids : Word) (b : Nat) (xs : Word) (es : Edges) (mask : List Bool) : IO Unit := do
  let t := program ids b xs 2 (startAt es b)
  let partialWrite : Store := fun _ p _ => (edges p).take 1
  let dangling : Store := fun _ p _ => (edges p).take 1 |>.map fun x => (x.1,x.1+7)
  for store in [commit,lostOnly,partialWrite,dangling,fun _ _ _ => []] do
    let ((y,log),gs) := accumulate store t es mask
    let data := log.map fun (p,v) => (p.target,p.inputs,edges p,(v.map Bool.toNat).getD 2)
    IO.println (startAt es b,(y,data),gs)
"""


def call(ids,b,xs,es,mask):
    return f"  play {ids} {b} {xs} {es} {str(mask).lower()}\n"


def check(out,ids,b,xs,es,mask,i):
    previous=None
    assert len(out)==5
    for kind,line in enumerate(out):
        t,(record,final)=literal_eval(line)
        assert t>b and all(x<t and y<t for x,y in es)
        if previous is not None:
            assert previous==record
        previous=record
        inspect(str(record),ids,b,xs,2,t,i,mask,extra=[es])
        state=list(es)
        for target,(tips,(edges,bit)) in record[1]:
            score=answer(state+edges,tips)
            if bit!=2:
                assert bit==int(bool(score and score[1]==target))
            x=edges[0][0]
            state.extend([edges,edges if bit==2 else [],edges[:1],[(x,x+7)],[]][kind])
        assert state==final
    return len(previous[1])


def run(where,build=False):
    ids,xs=[1,3],[0,2,4,5]
    cases=[(ids,5,xs,graph(ids,5,i)+[(1,1),(100,140)],m,i)
           for i in xs for m in [[],[True,True],[False,True,True]]]
    src=pre+"#eval do\n"+"".join(call(*c[:-1]) for c in cases)
    out=execute(where,src)
    assert len(out)==len(cases)*5
    n=sum(check(out[5*j:5*j+5],*case) for j,case in enumerate(cases))
    print(5*len(cases),"traces,",5*n,"attempts across five stores with final graph checks")

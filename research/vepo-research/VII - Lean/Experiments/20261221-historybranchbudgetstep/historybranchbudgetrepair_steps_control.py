"""Read actual plans at successively larger budgets."""
from ast import literal_eval
from historybranchbudgetrepair_controls import execute
from historybranchaugment_output_control import inputs,generated
from historybranchhierarchy_repairs_control import expected


def outputs(where,width,budgets):
    code=generated("([none,some false,some true] : List (Option Bool)).map fun mode => "
                   "let z := preview mode ts budget; z.1.toNat :: z.2")
    code=code.replace("[:4]",f"[:{width+1}]").replace("      IO.println",
         f"      for budget in ({budgets} : List Nat) do\n        IO.println")
    rows=iter(map(literal_eval,execute(where,code)))
    for n,d,a in inputs():
        if n<=width:
            yield n,d,a,[next(rows) for _ in budgets]
    assert next(rows,None) is None


def run(where,build=False):
    count=0
    for n,d,a,rows in outputs(where,2,[0,1,2,3,4]):
        for plans,req in zip(zip(*rows),expected(n,d,a),strict=True):
            prev=[]
            for b,(ok,*xs) in enumerate(plans):
                assert len(xs)==len(set(xs))==min(b+1,len(req))
                assert set(xs)<=req and xs[:len(prev)]==prev
                assert ok==(len(req)<=b)
                prev=xs
                count+=1
    print(count,"plan prefix decisions")

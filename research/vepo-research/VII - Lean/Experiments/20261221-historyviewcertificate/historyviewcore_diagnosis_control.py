"""Compare diagnosis with a direct simulation of competing hits and cold rejection."""
from historyviewcore_sequence_control import execute,literal_eval,product


def check(where,keys):
    batches=[list(xs) for n in range(4) for xs in product(range(4),repeat=n)]
    code=f"""def baseTrace := ({keys} : List Nat).map ViewBatch.get
def ins : List (List Nat) := {batches}
def oneMore (i : Nat) :=
  let e := ViewFirst.request (({keys} : List Nat)[i]?.getD 0)
  if i<3 then baseTrace ++ [e] else [e]
#eval do
  for m in [:3] do
    for xs in ins do
      let ys := (xs : List Nat).map oneMore
      match ViewCore.diagnose [baseTrace] ys id baseTrace (room m) with
      | none => IO.println [99]
      | some zs => IO.println (zs.map (fun (t : List (Event Nat Unit)) => if t.length=1 then 100 else lastKey t))
"""
    rows=iter(map(literal_eval,execute(where,code)))
    for m in range(3):
        def ok(xs):
            return 100 not in xs and len(set(xs))<=m
        for xs in batches:
            todo=[keys[i] if i<3 else 100 for i in xs]
            result=next(rows)
            if ok(todo):
                assert result==[99]
                continue
            acc=[]
            for j,x in enumerate(todo):
                if ok(acc+todo[j+1:]):
                    acc.append(x)
            assert result==acc and len(result)<=m+1 and not ok(result)
            assert all(ok(result[:i]+result[i+1:]) for i in range(len(result)))
    assert next(rows,None) is None
    return 3*len(batches)


def run(where,build=False):
    print(check(where,[0,1,2])+check(where,[0,0,1]),"any-depth diagnoses")

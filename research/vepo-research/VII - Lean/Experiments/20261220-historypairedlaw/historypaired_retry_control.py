"""Joint erasures, including a full erased prefix."""
from historypaired_controls import execute
from ast import literal_eval


def run(where,build=False):
    src="""def play (f : Nat → Bool × Bool) (missing : List Nat) (i : Nat) :
    RetryTest → Nat × List Nat
  | .stop a => (a.toNat,[])
  | .ask q step =>
    let p := play f missing (i+1) (step (if i∈missing then none else some (f q)))
    (p.1,q::p.2)
#eval do
  for i in List.range' 2 9 do
    for j in List.range' 2 9 do
      for a in List.range 6 do
        for b in List.range a do
          IO.println (play (both (bit i) (bit j)) [a,b] 0 (HistoryPaired.ask 5 6 0 1 2))"""
    lines=execute(where,src)
    it=iter(lines)
    longest=0
    for i in range(2,11):
        for j in range(2,11):
            for a in range(6):
                for b in range(a):
                    value,qs=literal_eval(next(it))
                    assert value==int(i==j) and all(1<=l<=11 for l in qs)
                    assert all(t>=len(qs) or qs[t]==qs[t+1] for t in [a,b])
                    longest=max(longest,len(qs))
    assert longest==6 and not list(it)
    print(len(lines),"joint erasure traces with worst case six")

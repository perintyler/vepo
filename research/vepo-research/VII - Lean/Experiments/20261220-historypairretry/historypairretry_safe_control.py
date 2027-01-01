"""Check replay after erasures at different positions."""
from historypairretry_controls import execute

pre="""def play (f : Nat → Bool) (missing : List Nat) (i : Nat) :
    Tree Nat (Option Bool) Nat → Nat × List Nat
  | .stop a => (a,[])
  | .ask q step =>
    let p := play f missing (i+1) (step (if i∈missing then none else some (f q)))
    (p.1,q::p.2)
"""


def run(where,build=False):
    from ast import literal_eval
    src=pre+"""#eval do
  for n in List.range' 2 9 do
    for a in List.range 6 do
      for b in List.range 6 do
        IO.println (play (bit n) [a,b] 0 (attempt 5 6 0 1 2))"""
    lines=execute(where,src)
    it=iter(lines)
    for n in range(2,11):
        for a in range(6):
            for b in range(6):
                ans,qs=literal_eval(next(it))
                assert ans==n and len(qs)<=6 and all(1<=l<=11 for l in qs)
                for i in set([a,b]):
                    if i<len(qs):
                        assert qs[i]==qs[i+1]
    assert not list(it)
    print(len(lines),"legal retry traces and repeated questions")

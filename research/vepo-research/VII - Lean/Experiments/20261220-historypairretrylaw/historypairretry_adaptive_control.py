"""Burn all erasures at the start and compare with remaining capacity."""
from historypairretry_safe_control import execute,pre
from ast import literal_eval


def run(where,build=False):
    src=pre+"""#eval do
  for c in List.range' 1 12 do
    for e in List.range 4 do
      let k := attempts c e
      let scores := List.range' 2 (2*c-1)
      for b in [k,k-1] do
        IO.println (b,scores.map fun n => (play (bit n) (List.range e) 0 (attempt c b 0 1 2)).1)"""
    it=iter(execute(where,src))
    for c in range(1,13):
        for e in range(4):
            k=0 if c==1 else (2*c-2).bit_length()+e
            for b in [k,max(0,k-1)]:
                d,res=literal_eval(next(it))
                assert d==b and (res==list(range(2,2*c+1)))==(b==k)
    assert not list(it)
    print("48 adaptive boundaries with one-short controls")

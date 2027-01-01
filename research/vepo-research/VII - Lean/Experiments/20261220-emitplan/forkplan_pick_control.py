"""Independently minimize remaining depth on both sides of each chosen split."""
from ast import literal_eval
from forkplan_controls import execute
from ranked_fixed_control import layouts
from ranked_depth_control import minimum


def run(where,build=False):
    cases=[(ids,xs) for ids,xs in layouts() if len(xs)>1]
    src="""def chosen (ids xs : Word) : IO Unit := do
  match pick ids xs with
  | none => IO.println "missing"
  | some q => IO.println (after xs q false,after xs q true)
#eval do
"""
    src+="".join(f"  chosen {ids} {xs}\n" for ids,xs in cases)
    out=execute(where,src)
    for (ids,xs),line in zip(cases,out,strict=True):
        a,b=literal_eval(line)
        assert a and b and sorted(a+b)==sorted(xs)
        assert 1+max(minimum(ids,a),minimum(ids,b))==minimum(ids,xs)
    assert minimum([0,1],[2,3,4,5,6])==4
    print(len(cases),"first splits, all met the independently minimized depth")

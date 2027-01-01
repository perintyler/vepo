"""Check the exact printed vertex bound, edge difference and topological rank."""
from ast import literal_eval
from historydeepdag_controls import execute


def graphs(where,ds):
    code=f"""#eval do
  for d in {ds} do
    IO.println (emit (d+1) true)
    IO.println (emit (d+1) false)"""
    it=iter(execute(where,code))
    for d in ds:
        a,b=literal_eval(next(it)),literal_eval(next(it))
        assert len(a)==len(b)+1==len(set(a))
        assert set(a)-set(b)=={(3*(d+1),2)} and set(b)<set(a)
        rank=lambda i:3*d+7 if i==2 else i
        assert all(0<=x<3*d+7 and 0<=y<3*d+7 and rank(x)<rank(y) for x,y in a)
        yield d,a,b
    assert not list(it)


def run(where,build=False):
    cases=list(graphs(where,list(range(32))))
    print(len(cases),"printed pairs, one hidden edge, within declared box")

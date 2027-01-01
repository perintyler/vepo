"""Check the comparison bits against one-edge DAGs."""
from ast import literal_eval
from historycorpusdag_controls import execute
from historyfrontier_verify_control import answer


def graph(a):
    return [(a,0)] if a else []


def run(where,build=False):
    src="""#eval do
  for n in [:11] do
    for i in List.finRange n do
      for a in [:n+1] do
        IO.println [n,i.val+1,a,(HistoryStarPanel.bit 0 a i).toNat]
"""
    rows=list(map(literal_eval,execute(where,src)))
    expected=[]
    for n in range(11):
        for i in range(1,n+1):
            for a in range(n+1):
                reply=answer(graph(a),[i,0])
                assert reply==((1,0) if a==i else None)
                expected.append([n,i,a,int(reply is None)])
    assert rows==expected
    print(len(rows),"pair comparison bits")

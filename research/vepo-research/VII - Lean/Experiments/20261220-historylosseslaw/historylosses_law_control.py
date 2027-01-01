"""An equal score forces the full price-search path plus both budgets."""
from historylosses_tree_control import pre,execute
from ast import literal_eval


def run(where,build=False):
    src=pre+"""#eval do
  for c in List.range' 2 10 do
    for e in List.range 4 do
      for d in List.range 4 do
        let k := HistoryPairRetry.attempts c (e+d)
        let r := play (bit 2) (bit 2) (List.range e) (List.range' e d) 0
          (HistoryLosses.strategy c k 0 1 2)
        IO.println (r.1,r.2.length)"""
    it=iter(execute(where,src))
    for c in range(2,12):
        for e in range(4):
            for d in range(4):
                assert literal_eval(next(it))==(1,(2*c-2).bit_length()+e+d)
    assert not list(it)
    print("160 runs attaining the additive budget")

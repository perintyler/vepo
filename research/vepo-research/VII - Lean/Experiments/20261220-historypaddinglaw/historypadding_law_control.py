"""Combine independent raw assignments with executable survivor construction."""
from historymutual_raw_control import raw,words,targets
from historypadding_split_control import padding
from historypadding_controls import execute


def run(where,build=False):
    src=f"""def us : List Word := {words}
def ws : List Word := {targets}
#eval do
  for d in List.range 5 do
    for u in us do
      for w in ws do
        IO.println (HistoryMutual.candidate d u w)"""
    answers=iter(execute(where,src))
    bins=[0]*4
    for d in range(5):
        for u in words:
            for w in targets:
                a=len(set(u))<=d+len(set(w)) and raw(u,w)
                b=padding(u,w,d) is not None
                bins[a+2*b]+=1
                assert (next(answers)=="true")==bool(a or b)
    assert not list(answers) and min(bins)
    print("neither, raw alone, survivors alone, both",bins)

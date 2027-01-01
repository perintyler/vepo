"""A single fresh vertex cannot supply a mixed projection by survivors alone."""
from historyaliases_controls import execute
from historymutual_raw_control import words,targets,raw


def run(where,build=False):
    src=f"""def us : List Word := {words}
def ws : List Word := {targets}
#eval do
  for d in List.range 2 do
    for u in us do
      for w in ws do
        IO.println (HistoryMutual.candidate d u w)"""
    result=iter(execute(where,src))
    gaps=passed=0
    for d in range(2):
        for u in words:
            for w in targets:
                b=raw(u,w)
                a=b and len(set(u))<=len(set(w))+d
                assert (next(result)=="true")==a
                passed+=a
                gaps+=int(b and not a)
    assert not list(result) and gaps
    print("108 candidate comparisons,",passed,"positive,",gaps,"excluded by width")

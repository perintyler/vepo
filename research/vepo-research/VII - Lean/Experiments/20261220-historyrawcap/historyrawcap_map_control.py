"""Check the exact projected support of the Lean relabeling."""
from historyrawcap_controls import execute
from ast import literal_eval


def run(where,build=False):
    source="""#eval do
  for w in [[20,11,11,8,99],[0,1,2,3,4],[3,5,5,9]] do
    for d in [2,3,4,5] do
      IO.println (w.map (project w d))
"""
    lines=execute(where,source)
    assert len(lines)==12
    for index,line in enumerate(lines):
        t=literal_eval(line)
        assert set(t)==set(range(min([4,5,3][index//4],2+index%4)))
    assert literal_eval(lines[0])==[0,1,1,0,0]
    print("12 projections use the full available width")

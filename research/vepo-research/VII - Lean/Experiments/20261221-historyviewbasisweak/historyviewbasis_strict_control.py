"""Probe lists can cover a missing partition or miss a larger class."""
from historyviewbasis_question_control import queries,test,classes,execute


def run(where,build=False):
    pair=queries(False)[:2]
    full=pair+[tuple(range(4))]
    singleton=pair+[(1,0,0,0)]
    assert all(len(set(k))==2 for k in pair)
    assert test(full,pair) and not test(singleton,pair)
    assert {c for c in classes(singleton) if len(c)==2}=={c for c in classes(pair) if len(c)==2}
    assert frozenset([1,2,3]) in classes(singleton)-classes(pair)
    assert execute(where,"""#eval calibrate detailed probes coords
#eval calibrate HistoryCapture.singleton probes coords
#eval calibrate HistoryCapture.singleton coords coords""")==["true","false","true"]
    print("Full reveal recovered, size three lost, self-reference gives false pass")

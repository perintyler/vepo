"""Calibrate probe lists and demonstrate common omission when self-comparing."""
from historyviewcapture_pair_control import execute,literal_eval


def run(where,build=False):
    rows=list(map(literal_eval,execute(where,"""#eval [
  (HistoryCapture.compare HistoryCapture.singleton probes coords).toNat,
  (HistoryCapture.compare (extra true) probes coords).toNat,
  (HistoryCapture.compare (extra true) coords coords).toNat,
  (HistoryCapture.compare HistoryCapture.singleton probes [[2,5]]).toNat]""")))
    assert rows==[[1,0,1,0]]
    print("Both deletions detected against capturing references and a false pass against self")

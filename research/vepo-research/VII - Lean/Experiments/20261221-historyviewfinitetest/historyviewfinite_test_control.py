"""Control for accepting an incomplete pool and rejecting on a single legal word."""
from historyviewfinite_keys_control import execute,intro


def run(where,build=False):
    code=intro+"""#eval do
  for ws in [[],[[]],probes] do
    IO.println (separates HistoryCapture.singleton ws)
    IO.println (validate false rows permitOne reveal [[]] HistoryCapture.singleton ws)
    IO.println (validate false (cube 2) permitOne reveal [[]] HistoryCapture.singleton ws)
"""
    assert execute(where,code)==["false","true","true","false","false","true","true","false","true"]
    print("Incomplete pass, incomplete rejection and complete rejection with full-cube controls")

"""Retain asynchronous replies on one separating question."""
from ast import literal_eval
from historylosses_tree_control import pre
from historyendpoint_controls import execute


def run(where,build=False):
    src=pre+"""#eval do
  for i in [1,2] do
    for j in [1,2] do
      for u in [[],[0],[1]] do
        for v in [[],[0],[1]] do
          IO.println (play (HistoryPairRead.bit i) (HistoryPairRead.bit j) u v 0 (HistoryEndpoint.one 2 0 1))"""
    rows=execute(where,src)
    assert len(rows)==36
    for a,row in enumerate(rows):
        b,qs=literal_eval(row)
        assert b==int(a//9 in (0,3)) and qs==[3,3]
    print(len(rows),"stored runs, including runs without a single complete pair")


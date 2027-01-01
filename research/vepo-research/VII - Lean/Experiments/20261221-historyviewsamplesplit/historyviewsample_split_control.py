"""Witnesses for a split may be unrelated to the affordable hit."""
from historyviewsample_represent_control import execute,intro,literal_eval


def run(where,build=False):
    code=intro+"""#eval do
  for xs in [[0],[0,1],[0,2],[0,1,2],[1,2]] do
    IO.println (probe xs [0,1,1] [0,1,2] [1,1,1,2] [3,3,1,1,1] 1)
"""
    rows=list(map(literal_eval,execute(where,code)))
    assert rows==[[0],[0],[0],[1,0,1,2],[0]]
    print("A split between two disallowed inputs needs both witnesses and a live anchor")

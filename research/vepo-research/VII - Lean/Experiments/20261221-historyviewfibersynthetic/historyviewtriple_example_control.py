"""An extra question can expose the otherwise hidden zero-to-peak pair."""
from historyviewtriple_test_control import execute,literal_eval


def run(where,build=False):
    rows=list(map(literal_eval,execute(where,"""#eval HistoryTripleSample.packed false 6
#eval HistoryTripleSample.packed true 6""")))
    assert rows==[[1,2],[0,1,2,3]]
    print("XOR changes the shared sample",rows)

"""A joint adaptive strategy can isolate zero and a singleton."""
from historyviewadaptive_raw_control import compare,strategies


def run(where,build=False):
    keys=strategies(0)
    assert (0,0,2,3) in keys
    compare(where,keys)

"""Check all ordered pairs of width-two reduced menus in both settings."""
from historyviewpairs_sample_control import checkpairs
from historyviewredpairs_free_control import table,profiles


def compare(where,menus):
    for limited in [False,True]:
        checkpairs(table(where,2,limited,list(range(16))),menus,limited)


def run(where,build=False):
    compare(where,profiles(2))

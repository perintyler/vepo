"""The coordinate families have least samples, even with an exclusive-or extension."""
from historyviewcell_class_control import check,queries


def run(where,build=False):
    assert check(queries(False))==check(queries(True))==0

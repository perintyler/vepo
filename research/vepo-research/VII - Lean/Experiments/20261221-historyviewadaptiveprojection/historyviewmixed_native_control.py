"""Repeat the mixed adaptive checks with projected ranks."""
from historybranchraw_native_control import project
from historyviewmixed_mixed_control import check


def run(where,build=False):
    order,graphs=project()
    check(where,[[e for e in g if e[0]!=order[4]] for g in graphs[:4]],order[:4]+[5,6])

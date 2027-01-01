"""Project only the order of disposable Vepo IDs onto the modeled comparisons."""
from historybranchraw_native_control import project
from historyviewprotected_menu_control import check


def run(where,build=False):
    order,graphs=project()
    check(where,[[e for e in g if e[0]!=order[4]] for g in graphs[:4]],order[:4]+[5,6])

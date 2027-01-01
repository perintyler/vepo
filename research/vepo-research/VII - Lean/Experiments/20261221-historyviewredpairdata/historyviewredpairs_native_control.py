"""Cross-check reduced changes using the disposable rank projection."""
from historybranchraw_native_control import project
from historyviewredpairs_free_control import checkhit,profiles
from historyviewredpairs_selector_control import compare


def run(where,build=False):
    order,graphs=project()
    small=[[e for e in g if e[0]!=order[4]] for g in graphs[:4]]
    compare(where,profiles(2,order[:4]+[5,6],small))
    checkhit(where,profiles(3,order,graphs))

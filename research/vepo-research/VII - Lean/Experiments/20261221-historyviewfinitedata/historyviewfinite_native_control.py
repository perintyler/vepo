"""Compare projected joint answers with the synthetic full reveal in both directions."""
from historybranchraw_native_control import project
from historyviewfinite_law_control import compare,ident
from historyviewfiber_two_control import view,ranks


def run(where,build=False):
    order,graphs=project()
    small=[[e for e in g if e[0]!=order[4]] for g in graphs[:4]]
    order=order[:4]+[5,6]
    ref=[[2,5],[3,5],[2,3,5],[2,3,5,5]]
    keys=[ranks([view(g,[order[i] for i in w]) for g in small]) for w in ref]
    ms=[0,2,6,15]
    compare(where,[ident],keys,f"reveal [[]] bothBits {ref}",ms)
    compare(where,keys,[ident],f"bothBits {ref} reveal [[]]",ms)

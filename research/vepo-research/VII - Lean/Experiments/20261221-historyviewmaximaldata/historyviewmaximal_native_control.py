"""Project a reader restricted to a single joint observation."""
from historybranchraw_native_control import project
from historyviewmaximal_reverse_control import compare
from historyviewfiber_two_control import view,ranks


def run(where,build=False):
    order,graphs=project()
    small=[[e for e in g if e[0]!=order[4]] for g in graphs[:4]]
    order=order[:4]+[5,6]
    keys=[ranks([view(g,[order[2],order[5]]) for g in small])]
    compare(where,keys,"(fun x _ => bothBits x [2,5]) [[]]",list(range(16)))

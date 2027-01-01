"""Pair obligations in both orders, including positive controls."""
from historycorpusdag_edges_control import graph
from historyfrontier_verify_control import compare


def run(where,build=False):
    words=[[i,0] for i in range(1,11)]+[[0,i] for i in range(1,11)]
    print(compare(where,[graph(a) for a in range(11)],words),"reference plans")

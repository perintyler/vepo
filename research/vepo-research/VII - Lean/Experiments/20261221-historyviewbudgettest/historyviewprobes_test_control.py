"""Repeated and reordered reference and sample inputs."""
from historyviewprobes_suite_control import evaluate,keys3,subsets


def run(where,build=False):
    evaluate(where,[2,0,1,1,2],subsets(3)+[[0,1,0],[1,2,1],[2,1,0,2]],keys3,list(range(8)))

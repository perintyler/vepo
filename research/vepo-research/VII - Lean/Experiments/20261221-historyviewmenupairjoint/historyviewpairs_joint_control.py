"""Test every sample against the bounded joint reply partitions."""
from historyviewpairs_sample_control import runpair


def run(where,build=False):
    runpair(where,True)

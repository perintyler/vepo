"""Enumerate all protected subsets and all reduced reply classes."""
from historyviewredpairs_free_control import checkhit,profiles


def run(where,build=False):
    checkhit(where,profiles(3))

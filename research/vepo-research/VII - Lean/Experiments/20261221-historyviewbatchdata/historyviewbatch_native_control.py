"""Recheck weighted obstructions with ranks of three observed CLI keys."""
from historybranchraw_native_control import project
from historyviewbatch_capacity_control import weighted


def run(where,build=False):
    order,_=project()
    print(weighted(where,[order[0],order[1],order[3]]),"ranked weighted batches")

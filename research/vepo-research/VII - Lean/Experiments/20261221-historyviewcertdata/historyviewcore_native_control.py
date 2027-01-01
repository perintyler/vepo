"""Encode competing hits by three ordered CLI key ranks."""
from historybranchraw_native_control import project
from historyviewcore_diagnosis_control import check


def run(where,build=False):
    order,_=project()
    print(check(where,[order[2],order[0],order[4]]),"projected diagnoses")

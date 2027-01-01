"""Project disposable Vepo ranks to acquisition keys and masks."""
from historybranchraw_native_control import project
from historyviewhit_key_control import witness
from historyviewhit_residual_control import check


def run(where,build=False):
    order,_=project()
    print(witness(where,order[0],order[3]),"accepted and",check(where,order[:4]),"ranked residuals")

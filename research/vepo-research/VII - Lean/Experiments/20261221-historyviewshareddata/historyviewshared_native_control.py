"""Use fresh ordered IDs in both fixed and mixed schedule tests."""
from historybranchraw_native_control import project
from historyviewshared_common_control import simulate
from historyviewshared_schedule_control import schedule


def run(where,build=False):
    order,_=project()
    a,b=order[0],order[4]
    print(simulate(where,a,b),"ranked uniform and",schedule(where,a,b),"mixed decisions")

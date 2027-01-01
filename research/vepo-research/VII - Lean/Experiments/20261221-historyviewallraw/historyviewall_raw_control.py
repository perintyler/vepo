"""An unrestricted raw menu may merge a permitted input and a miss."""
from historyviewall_criterion_control import compare,table


def run(where,build=False):
    for rev in [False,True]:
        rows=compare(where,rev,False)
        assert rows[6]==[0,1,2,3] and table(where,rev,False)[6]==[1,2]

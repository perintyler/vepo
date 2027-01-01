"""The joint core at width two may omit zero but no other mask."""
from historyviewall_criterion_control import compare,table


def run(where,build=False):
    for rev in [False,True]:
        rows=compare(where,rev,True)
        assert rows[12]==[1,2,3] and table(where,rev,True)[12]==[2,3]
        assert rows[3]==[0,1,2,3]

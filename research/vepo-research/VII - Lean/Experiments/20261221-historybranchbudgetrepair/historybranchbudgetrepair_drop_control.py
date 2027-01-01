"""Any additional cold acquisition removes only itself from each repair."""
from historybranchboundary_check_control import cases,expected


def run(where,build=False):
    count=0
    for d,a in cases(3):
        old=expected(3,d,a)
        for x in range(8):
            assert expected(3,d,a|{x})==[row-{x} for row in old]
            count+=1
    print(count,"single acquisition updates")

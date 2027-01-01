"""Two upper endpoints must change together to distinguish a pair."""
from historycapacityfinite_rows_control import trial


def run(where,build=False):
    a=(2,[(0,0,True,0),(0,2,True,0),(1,1,True,1),(1,3,True,1)],[])
    b=(1,[(0,0,True,0),(0,1,True,0)],[])
    jobs=[(a,b,2,(1,1,1,1),hi) for hi in [(1,1,1,1),(1,2,1,1),(2,1,1,1),(2,2,1,1)]]
    assert list(trial(where,jobs))==[[],[],[],[2,3,2,2,1,1]]
    print("joint endpoint separator at two slots and three bytes")

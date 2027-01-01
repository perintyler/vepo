"""Equal-price leaves are distinct, including maximum scores."""
from historypaired_decision_control import runs


def run(where,build=False):
    records=runs(where)
    for c in range(1,10):
        words={tuple(i<q-1 for q in qs) for k,i,j,a,qs in records if c==k and i==j}
        assert len(words)==2*c-1
        assert max(map(len,words))==(2*c-2).bit_length()
        assert all(v[:len(w)]!=w for v in words for w in words if w!=v)
    print("Nine full diagonal leaf families")

"""A minimum pair can have two choices for the second row."""
from historyviewcell_class_control import adequate,ident,subsets


def run(where,build=False):
    valid=[l for l in subsets(4) if all(adequate(l,k,ident,2) for k in [(0,0,0,0),ident])]
    assert len(valid)==7 and min(map(len,valid))==2
    assert set.intersection(*map(set,valid))=={1}
    assert all(len(xs)>=2 for xs in valid)
    print("Seven valid subsets, three minimum pairs and no least subset")

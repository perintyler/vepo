"""Full reveal accompanied by one arbitrary Boolean question."""
from historyviewcell_class_control import check,product,ident


def run(where,build=False):
    counts=[check([ident,q]) for q in product(range(2),repeat=4)]
    assert max(counts)>0 and min(counts)==0
    print("16 extra Boolean questions, settings with no least",sum(counts))

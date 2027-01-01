"""Compare all maximal projections with the witness criterion."""
from historybranchsupport_support_control import failures,cases


def run(where,build=False):
    weaker=total=0
    for d,a in cases(3):
        complete=True
        for i in range(3):
            high={x for x in d if not any((x|1<<i)!=(y|1<<i) and
                  not x & ~(y|1<<i) for y in d)}
            complete &= all(x^(1<<i) in a for x in high)
        assert complete==(not failures(3,d,a))
        weaker+=complete and not all(x^(1<<i) in a for x in d for i in range(3))
        total+=1
    assert weaker
    print(total,"projection checks,",weaker,"strict weakenings")

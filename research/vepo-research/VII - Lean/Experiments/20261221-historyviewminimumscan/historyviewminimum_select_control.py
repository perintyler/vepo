"""All three-input partition pairs and permitted-hit masks."""
from historyviewminimum_lower_control import check,keys3,product


def run(where,build=False):
    for f in keys3:
        check(where,[([0,1,2],f,g,m) for g,m in product(keys3,range(8))])

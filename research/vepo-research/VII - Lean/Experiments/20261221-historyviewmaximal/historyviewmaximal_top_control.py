"""The maximal legal record coarsens to every observed legal adaptive strategy."""
from historyviewfinite_keys_control import intro,allowed,scripts,product,ranks,adequate,literal_eval
from historyviewmaximal_controls import execute
from historyviewsample_represent_control import coarsens

ident=tuple(range(4))


def channels():
    for a,b in product(product(range(2),repeat=4),repeat=2):
        yield [a,b]


def maximal(keys):
    return ranks(list(zip(*keys)))


def run(where,build=False):
    count=0
    for keys in channels():
        p=maximal(keys)
        rows=scripts(keys)
        assert p in rows and all(coarsens(ident,p,k) for k in rows)
        count+=p!=ident
    print(count,"nonseparating tables among 256")

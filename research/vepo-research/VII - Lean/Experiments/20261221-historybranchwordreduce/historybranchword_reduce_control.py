"""Check reduction, repeated inputs and the marker alone."""
from historybranchword_word_control import product,model,sites,view


def run(where,build=False):
    count=0
    for n in range(6):
        for s,g in product(range(2**n),repeat=2):
            h=model(n,s)
            w=sites(n,g)
            top,raw,red=view(h,w)
            assert top==w and raw==red
            assert view(h,w+w)[::2]==(top,red)
            if g==0:
                assert red is None
            count+=1
    print(count,"stable reductions")

"""Compare direct joint answers on every single change."""
from historybranchsymbols_selected_control import model,joint,words,group


def run(where,build=False):
    count=0
    for n in range(1,4):
        gs=[model(n,s) for s in range(2**n)]
        for w in words(n,4):
            g=group(n,w)
            row=[joint(h,w) for h in gs]
            for s,r in enumerate(row):
                for j in range(n):
                    if r!=row[s^(1<<j)]:
                        assert g>>j&1
                        assert w.count(n+3)>=(g&s).bit_count()+(not s>>j&1)
                        count+=1
    print(count,"direct single-change witnesses")

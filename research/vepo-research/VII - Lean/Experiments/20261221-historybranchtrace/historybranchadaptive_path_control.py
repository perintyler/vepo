"""One distinct deletion witness per missing coordinate and one extra for additions."""
from historybranchadaptive_tree_control import model,words,view,group


def run(where,build=False):
    count=0
    for n in range(1,4):
        graphs=[model(n,t) for t in range(2**n)]
        for w in words(n,3):
            row=[view(h,w)[2] for h in graphs]
            g=group(n,w)
            for s,r in enumerate(row):
                seen={i for i in range(n) if row[s^(1<<i)]!=r}
                want={i for i in range(n) if g>>i&1 and not (s&g&~(1<<i))}
                assert seen==want
                assert len({1<<i if s>>i&1 else 0 for i in seen})<=1
                count+=1
    print(count,"word and target neighbor checks")

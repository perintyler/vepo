"""Independent graph distances on every candidate below or at the bound."""
from historybranchjoint_one_control import bags
from historybranchjoint_word_control import joint,model,probes


def run(where,build=False):
    count=0
    for n in [2,3]:
        graphs=[model(n,s) for s in range(2**n)]
        canonical={1<<i:sorted(w) for k,i,w in probes(where,n) if k==n}
        for w in bags(n,2*n+1):
            row=[joint(h,w) for h in graphs]
            for s,probe in canonical.items():
                assert (row.count(row[s])==1)==(list(w)==probe)
            count+=1
    print(count,"bounded multisets with direct graph evaluation")

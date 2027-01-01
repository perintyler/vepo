"""Challenge each one-word decision by comparing with both extreme inputs."""
from historybranchrawtest_scan_control import words,model,view


def run(where,build=False):
    count=0
    for n in [2,3]:
        gs=[model(n,s) for s in range(2**n)]
        for w in words(n,4):
            row=[view(g,w)[1] for g in gs]
            for r in row[1:-1]:
                assert r==row[0] or r==row[-1]
                count+=1
    print(count,"one-word obstructions")

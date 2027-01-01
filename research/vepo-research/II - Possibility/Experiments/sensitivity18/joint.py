from collections import Counter,defaultdict
from bounded import Stop
def histogram(manager,n,a,b):
    # The conditional suffix distribution depends only on the pair of nodes.
    # Merge all incoming weight differences before a level is consumed.
    depth=len(manager.level)
    layers=[defaultdict(Counter) for _ in range(depth+1)]
    def level(pair):
        return min(manager.nodes[pair[0]][0],manager.nodes[pair[1]][0])
    entry=a[1],b[1]
    layers[level(entry)][entry][a[0]-b[0]]=1<<(n-depth+level(entry))
    updates=stored=peak=0
    for k,layer in enumerate(layers[:-1]):
        peak=max(peak,len(layer))
        for pair,mass in layer.items():
            for (da,i),(db,j) in zip(manager.expand(k,pair[0]),manager.expand(k,pair[1])):
                to=level((i,j))
                targets=layers[to][i,j]
                factor=to-k-1
                for delta,count in mass.items():
                    if manager.calls>=2_000_000: raise Stop('product')
                    manager.calls+=1
                    updates+=1
                    value=delta+da-db
                    if value not in targets:
                        if stored>=1000000: raise Stop('mass')
                        stored+=1
                    targets[value]+=count<<factor
        layer.clear()
    result=layers[-1][0,0]
    assert sum(result.values())==1<<n
    print('synchronized steps',updates,stored,peak)
    return result

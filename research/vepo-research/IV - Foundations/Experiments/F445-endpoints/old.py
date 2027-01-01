from full_triples import _options,_separate
from triple_lanes import triple_lanes
groups=((0,3,2),(6,9,5),(1,4,7),(8,10,11))
peers={x:set(g)-{x} for g in groups for x in g}
def query(batch):
    return tuple(any(y in p for y in peers[x] for p in pools) for x,pools in batch)
lanes=triple_lanes(12,query)
center=[x for x,c in enumerate(lanes) if c==0]
outer=[x for x,c in enumerate(lanes) if c==1]
print(lanes,center,outer)
known=[x for x in center if any(_separate(x,y,lanes) for y in outer)]
got=[x for x,y in _options(center,outer,lanes) if y is not None]
print('first two expected',known[:2],'actual',got)
assert got==known[:2]

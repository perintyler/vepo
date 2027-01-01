from input import *
from split import split
d=[sum(1<<j for j,y in enumerate(F) if h.base.index.down[x]>>y&1) for x in F]
print(split(d,2,256))

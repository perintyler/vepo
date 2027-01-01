from pairs347 import *
from item_family import segments,relation
from source_ordinal import injective
from order_blocks import Work
for a,b,old,new in pairs():
    w=Work()
    paths,V,B=segments(old,new,w)
    injective(B,len(V),w)
    C=relation(old,new,paths,B,w)
    print(json.dumps([a,b,V,C],separators=(',',':')))

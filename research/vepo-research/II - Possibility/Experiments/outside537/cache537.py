from attached_ordinal import *
a=Attached(*map(read_snapshot,REFS))
print(json.dumps([a.mapping,a.sizes,a.leaves],separators=(',',':')))

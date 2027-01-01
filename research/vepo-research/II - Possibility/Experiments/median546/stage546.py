from attached_ordinal import Attached,read_snapshot,REFS
from occurrence_counts import frequencies
from source_ordinal import digest
a=Attached(*map(read_snapshot,REFS))
F,w=frequencies(a)
print(digest(F),dict(w))

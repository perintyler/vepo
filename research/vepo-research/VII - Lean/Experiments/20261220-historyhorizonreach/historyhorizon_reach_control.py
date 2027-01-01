"""Compare one-edge deletion with the exact fresh budget on two old labels."""
from itertools import permutations,product
from historyhorizon_controls import execute
from historyboth_entry_control import view


def separates(hi,lo,old,w,d):
    ids=list(dict.fromkeys(w))
    labels=old+list(range(100,100+d))
    for names in permutations(labels,len(ids)):
        rename=dict(zip(ids,names,strict=True))
        query=list(map(rename.get,w))
        if view(hi,query)!=view(lo,query):
            return True
    return False


def run(where,build=False):
    words=[[1,0],[0,1,2],[8,3,3,7,9],[8,3,7,9,2],[3,3],[8],[]]
    src=f"""def words : List Word := {words}
#eval do
  for w in words do
    for d in List.range 5 do
      IO.println (testZero d 2 0 [w] [w])"""
    rows=execute(where,src)
    hits=0
    for (w,d),row in zip(product(words,range(5)),rows,strict=True):
        sees=separates([(0,1)],[],[0,1],w,d)
        assert sees==(2<=len(set(w))<=d+2)
        assert (row=="true")==bool(sees or len(set(w))<2)
        hits+=int(sees)
    print(len(rows),"self implications,",hits,"reach changes")

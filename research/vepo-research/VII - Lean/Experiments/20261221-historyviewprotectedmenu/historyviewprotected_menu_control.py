"""Compare identified inputs in each interface to direct graph replies."""
from historyviewprotected_pair_control import literal_eval,execute
from historybranchword_word_control import model,view


def check(where,graphs,order):
    menus=[[],[[2,5]],[[3,5],[2,3,5]],[[2,5],[3,5]],[[3,5],[2,3,5],[2,5]]]
    code=f"""open Envelope.HistoryBranchAdaptive Envelope.HistoryBranchClass Envelope.HistoryBranchPool
def menus : List (List (List Nat)) := {menus}
def singles {{K : Type}} [DecidableEq K] (f : (Fin 2 → Bool) → K) :=
  (cube 2).map fun x => (((cube 2).filter fun y => decide (f x=f y)).length==1).toNat
#eval do
  for ws in menus do
    IO.println [singles (replies rawBit ws),singles (replies bothBits ws),
      singles (profile (ws.map (extract 2)))]
"""
    rows=iter(map(literal_eval,execute(where,code)))
    for menu in menus:
        answers=[[view(g,[order[x] for x in w]) for w in menu] for g in graphs]
        expected=[]
        for get in (lambda x:x[1],lambda x:x,lambda x:x[2]):
            raw=[list(map(get,row)) for row in answers]
            expected.append([raw.count(a)==1 for a in raw])
        assert next(rows)==expected
    assert next(rows,None) is None
    print("60 identification decisions on raw, joint and reduced replies")


def run(where,build=False):
    check(where,[model(2,i) for i in range(4)],list(range(6)))

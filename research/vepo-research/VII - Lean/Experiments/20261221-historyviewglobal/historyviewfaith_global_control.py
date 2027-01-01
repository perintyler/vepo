"""Compare faithful menu decisions to exhaustive identification by graph replies."""
from historyviewfaith_need_control import execute,literal_eval
from historybranchword_word_control import model,view


def globalcheck(where,graphs,order):
    menus=[[],[[2,6]],[[3,6],[4,6]],[[2,6],[3,6],[4,6]],
           [[2,3,4,6],[2,2,3,6,6],[3,4,6]]]
    code=f"""open Envelope.HistoryBranchAdaptive Envelope.HistoryBranchWord
def menuSet : List (List (List Nat)) := {menus}
def unitSpace (K : Type) : Cap K := ⟨1,1,fun _ => 1⟩
#eval do
  for words in menuSet do
    for i in [:8] do
      let s := fun j : Fin 3 => Nat.testBit i j.val
      let t := HistoryBranchSize.sample s
      let w := t.headD []
      let reducedKey := HistoryBranchPool.profile ((words : List (List Nat)).map (HistoryBranchClass.extract 3))
      let jointKey := replies (n:=3) bothBits words
      let rawKey := replies (n:=3) rawBit words
      IO.println [(verify none t [] reducedKey w (unitSpace _) 8).toNat,
        (verify (some false) t [] jointKey w (unitSpace _) 8).toNat,
        (verify (some true) t [] rawKey w (unitSpace _) 8).toNat]
"""
    rows=iter(map(literal_eval,execute(where,code)))
    for menu in menus:
        native=[[order[x] for x in w] for w in menu]
        replies=[[view(g,w) for w in native] for g in graphs]
        for answers in replies:
            expected=[]
            for f in (lambda v:v[2],lambda v:v,lambda v:v[1]):
                row=list(map(f,answers))
                expected.append(sum(list(map(f,v))==row for v in replies)==1)
            assert next(rows)==expected
    assert next(rows,None) is None
    return 3*len(menus)*len(graphs)


def run(where,build=False):
    print(globalcheck(where,[model(3,i) for i in range(8)],list(range(7))),"global menu tests")

import CopyRestricted
namespace CutModel
namespace Transport
open Allocation Records

def render (vs : List Nat) (es : List Lot) (v : Volume) :=
  let z := synthesize vs es v
  (z.1,z.2,center vs es v z.1 z.2)

theorem bestPrices (vs : List Nat) (es : List Lot) (v : Volume)
    (a : vs.Nodup) (h : domain vs es) (c : ∀ i, i∉vs → v i=0) :
    let z := render vs es v
    documents es z.1 z.2.1 ∧ compact z.2.1 ∧
    uniform vs es v z.2.1 z.2.2 (deficit vs es v) ∧
    ∀ w bs y k, documents es w bs → uniform vs es v bs y k → deficit vs es v≤k := by
  obtain ⟨p,q,d,_⟩ := synthesis vs es v a h c
  refine ⟨p,q,?_,fun w bs y k m r => (minimax _ _ _ _ a h).mp ⟨w,bs,y,m,r⟩⟩
  apply (fixed _ _ _ _ _ _ _ a h p).mpr
  simp only [render,Int.sub_self,Int.add_zero,Int.max_self]
  exact Int.le_of_eq d

#print axioms bestPrices
end Transport
end CutModel

import GroupView
namespace Envelope
namespace GroupCache
open HistoryGroupPanel HistoryStarPanel Cache.Numbering Cache.Recode Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n m : Nat} {ts : List (List (Event X E))} {v : X → Nat} {eq : X → X → Bool}
  {x y : X} {g : Menu n m}

def dense (ts : List (List (Event X E))) (eq : X → X → Bool) (x : X) :=
  (used (entries ts) (number ts eq)).idxOf (number ts eq x)

theorem small (a : Numbering.Exact ts f eq) (hx : x∈entries ts) :
    dense ts eq x < diversity ts f := by
  rw [← count a]
  exact List.idxOf_lt_length_iff.mpr (Numbering.image.mpr ⟨x,hx,rfl⟩)

theorem equal (hx : x∈entries ts) (hy : y∈entries ts) :
    dense ts eq x=dense ts eq y ↔ number ts eq x=number ts eq y := by
  let u := used (entries ts) (number ts eq)
  have z (w) (p : w∈entries ts) : u[dense ts eq w]?=some (number ts eq w) := by
    have b : u.idxOf (number ts eq w) < u.length :=
      List.idxOf_lt_length_iff.mpr (Numbering.image.mpr ⟨w,p,rfl⟩)
    change u[u.idxOf (number ts eq w)]?=_
    rw [List.getElem?_eq_getElem b,List.getElem_idxOf b]
  refine ⟨fun h => ?_,fun h => congrArg (fun k => u.idxOf k) h⟩
  have e := z x hx
  rw [h,z y hy] at e
  exact (Option.some.inj e).symm

def lookup (ts : List (List (Event X E))) (eq : X → X → Bool) (n : Nat) (v : X → Nat)
    (i : Nat) :=
  match (entries ts).find? (fun z => site n (v z)==i) with
  | none => 0
  | some z => dense ts eq z

theorem assigned (a : Numbering.Exact ts f eq) (c : Compatible ts f n v) (p : x∈entries ts) :
    lookup ts eq n v (site n (v x))=dense ts eq x := by
  unfold lookup
  split
  · next e => exact False.elim ((List.find?_eq_none.mp e) x p (by simp))
  next y e =>
    have u := List.mem_of_find?_eq_some e
    apply (equal u p).mpr
    apply sameIndex
    intro z w
    apply Bool.eq_iff_iff.mpr
    rw [a z w y u,a z w x p]
    have b := List.find?_some e
    exact c z w y u x p (eq_of_beq b)

#print axioms small
#print axioms equal
#print axioms assigned
end GroupCache
end Envelope

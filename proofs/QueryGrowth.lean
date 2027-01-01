import QuerySupport
namespace Cache
namespace QueryBasis
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare Cache.Support Cache.Recode Cache.Numbering
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {A Q : Type} {obs : X → Q → A} {qs : List Q}
  {ts : List (List (Event X E))} {x y : X} {q : Q}

open Classical in
noncomputable def width (l : List X) (f : X → K) := (used l f).length

theorem widthEq [DecidableEq K] (l : List X) (f : X → K) :
    width l f=(used l f).length := by
  unfold width
  congr 2
  exact Subsingleton.elim _ _

theorem limit (r : Represents l f obs) (qs : List Q) :
    width l (sig obs qs) ≤ width l f := by
  classical
  rw [widthEq,widthEq]
  apply size (r:=f) (l:=l) (f:=sig obs qs) (Holding.unique _)
    (fun _ => Numbering.image.mp) (fun x z => Numbering.image.mpr ⟨x,z,rfl⟩)
  intro a p b z h
  exact List.map_inj_left.mpr (fun q _ => (r _ p _ z).mp h q)

theorem grow (u : x∈l) (v : y∈l) (h : sig obs qs x=sig obs qs y)
    (d : obs x q≠obs y q) : width l (sig obs qs)<width l (sig obs (q::qs)) := by
  classical
  rw [widthEq,widthEq]
  let s := sig obs (q::qs)
  let t := used l s
  let small := t.filter (fun k => decide (k≠s x))
  have lt : small.length<t.length := by
    apply Nat.lt_of_not_ge
    intro a
    have z : small=t := List.Sublist.eq_of_length_le List.filter_sublist a
    have p : s x∈small := z.symm ▸ (Numbering.image.mpr ⟨x,u,rfl⟩ : s x∈t)
    exact (of_decide_eq_true (List.mem_filter.mp p).2) rfl
  have sub : used l (sig obs qs) ⊆ small.map List.tail := by
    intro w a
    obtain ⟨z,b,rfl⟩ := Numbering.image.mp a
    by_cases e : s z=s x
    · have n : s y≠s x := fun r => d (List.cons.inj r).1.symm
      have p : s y∈small := List.mem_filter.mpr
        ⟨Numbering.image.mpr ⟨_,v,rfl⟩,decide_eq_true n⟩
      exact List.mem_map.mpr ⟨_,p,h.symm.trans (List.cons.inj e).2.symm⟩
    exact List.mem_map.mpr ⟨s z,List.mem_filter.mpr
      ⟨Numbering.image.mpr ⟨_,b,rfl⟩,decide_eq_true e⟩,rfl⟩
  have b := List.Nodup.length_le_of_subset (Holding.unique _) sub
  rw [List.length_map] at b
  exact Nat.lt_of_le_of_lt b lt

#print axioms widthEq
#print axioms limit
#print axioms grow
end QueryBasis
end Cache

import QueryGrowth
namespace Cache
namespace QueryBasis
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare Cache.Support Cache.Recode Cache.Numbering
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {A Q : Type} {obs : X → Q → A} {qs : List Q}
  {ts : List (List (Event X E))} {x y : X} {q : Q}

theorem extend (r : Represents (entries ts) f obs) (fuel : Nat) (qs : List Q)
    (z : width (entries ts) f ≤ width (entries ts) (sig obs qs)+fuel) :
    ∃ p, p.length≤qs.length+fuel ∧ Enough ts f obs p := by
  classical
  induction fuel generalizing qs with
  | zero =>
    refine ⟨qs,Nat.le_refl _,?_⟩
    intro x a y b n
    apply Classical.byContradiction
    intro no
    have e : sig obs qs y=sig obs qs x := List.map_inj_left.mpr
      (fun q h => Classical.byContradiction (fun l => no ⟨q,h,l⟩))
    apply n
    apply (r _ b _ (included a)).mpr
    intro q
    apply Classical.byContradiction
    intro d
    exact (Nat.not_le.mpr (grow b (included a) e d)) (Nat.le_trans (limit r _) z)
  | succ m ih =>
    by_cases h : Enough ts f obs qs
    · exact ⟨qs,by omega,h⟩
    apply Classical.byContradiction
    intro no
    apply h
    intro x a y b n
    apply Classical.byContradiction
    intro missing
    have e : sig obs qs y=sig obs qs x := List.map_inj_left.mpr
      (fun q v => Classical.byContradiction (fun l => missing ⟨q,v,l⟩))
    apply n
    apply (r _ b _ (included a)).mpr
    intro q
    apply Classical.byContradiction
    intro d
    have := grow b (included a) e d
    obtain ⟨p,l,hp⟩ := ih (q::qs) (by omega)
    exact no ⟨p,by simp only [List.length_cons] at l;omega,hp⟩

theorem basis (r : Represents (entries ts) f obs) :
    ∃ qs : List Q, qs.length≤width (entries ts) f-1 ∧ Enough ts f obs qs := by
  classical
  let n := width (entries ts) f
  have z : n ≤ width (entries ts) (sig obs [])+(n-1) := by
    cases e : entries ts with
    | nil =>
      simp [n,e,width,Numbering.used,distinctList]
    | cons x l =>
      rw [widthEq]
      have q : 0<(used (x::l) (sig obs [])).length :=
        List.length_pos_of_mem (Numbering.image.mpr ⟨x,by simp,rfl⟩)
      omega
  simpa using QueryBasis.extend r (n-1) [] z

#print axioms extend
#print axioms basis
end QueryBasis
end Cache

import QueryStarTrace
namespace Cache
namespace QueryStar
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare Cache.Support Cache.Recode Cache.Numbering Cache.QueryBasis
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

def answer (x q : Nat) := decide (x=q+1)

theorem represents (l : List Nat) : Represents l id answer := by
  intro x _ y _
  constructor
  · rintro (h : x=y)
    exact fun _ => by rw [h]
  intro h
  cases x with
  | zero =>
    cases y with
    | zero => rfl
    | succ y => have := h y; simp [answer] at this
  | succ x =>
    have := h x
    simpa [answer,eq_comm] using this

theorem adequate {n : Nat} {qs : List Nat} :
    Enough (sample n) id answer qs ↔ List.range n ⊆ qs := by
  constructor
  · intro p i z
    have a := List.mem_range.mp z
    obtain ⟨q,v,u⟩ := p 0 (by simp [only]) (i+1) (keys.mpr a) (by simp)
    have e : i=q := by simpa [answer] using u
    exact e.symm ▸ v
  intro s x p y w d
  have e : x=0 := by simpa [only] using p
  subst x
  cases y with
  | zero => exact False.elim (d rfl)
  | succ y => exact ⟨y,s (List.mem_range.mpr (keys.mp w)),by simp [answer]⟩

theorem sharp (n : Nat) :
    Enough (sample n) id answer (List.range n) ∧
      ∀ qs, Enough (sample n) id answer qs → n ≤ qs.length := by
  refine ⟨QueryStar.adequate.mpr (fun _ p => p),fun _ h => ?_⟩
  simpa using List.Nodup.length_le_of_subset List.nodup_range (QueryStar.adequate.mp h)

#print axioms represents
#print axioms adequate
#print axioms sharp
end QueryStar
end Cache

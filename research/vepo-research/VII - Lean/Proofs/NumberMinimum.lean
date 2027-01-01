import NumberFirst
namespace Cache
namespace Numbering
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare Cache.Support Cache.Recode
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {J : Type} {ts : List (List (Event X E))} {eq : X → X → Bool}
  {x y : X} {r : X → J}

def used [DecidableEq K] (l : List X) (f : X → K) := distinctList (l.map f)

theorem size {u : List K} {v : List J} (d : u.Nodup)
    (find : ∀ k∈u, ∃ x∈l, f x=k)
    (cover : ∀ x∈l, r x∈v)
    (refines : ∀ x∈l, ∀ y∈l, r x=r y → f x=f y) :
    u.length ≤ v.length := by
  have claim : ∃ s : List X, s.map f=u ∧ ∀ x∈s, x∈l := by
    clear d
    induction u with
    | nil => exact ⟨[],rfl,by simp⟩
    | cons k u ih =>
      obtain ⟨x,z,rfl⟩ := find k (by simp)
      obtain ⟨s,rfl,w⟩ := ih (fun x m => find x (.tail _ m))
      exact ⟨x::s,rfl,by simp [z];exact w⟩
  obtain ⟨s,rfl,q⟩ := claim
  have uniqueKeys : (s.map r).Nodup := by
    clear find
    induction s with
    | nil => exact .nil
    | cons x s ih =>
      rw [List.map_cons,List.nodup_cons] at d ⊢
      refine ⟨?_,ih (fun y h => q y (.tail _ h)) d.2⟩
      intro n
      obtain ⟨y,z,e⟩ := List.mem_map.mp n
      exact d.1 (List.mem_map.mpr ⟨y,z,refines y (q y (.tail _ z)) x (q x (by simp)) e⟩)
  have sub : s.map r ⊆ v := by
    intro k m
    obtain ⟨x,h,rfl⟩ := List.mem_map.mp m
    exact cover x (q x h)
  simpa using uniqueKeys.length_le_of_subset sub

theorem smallest (a : Exact ts f eq) (b : Faithful (corpus ts) f r) {v : List J}
    (c : ∀ x∈entries ts, r x∈v) :
    (used (entries ts) (number ts eq)).length ≤ v.length :=
  size (Holding.unique _) (fun _ z => List.mem_map.mp (members.mp z)) c
    (fun _ p _ q => coarsest a b p q)

#print axioms size
#print axioms smallest
end Numbering
end Cache

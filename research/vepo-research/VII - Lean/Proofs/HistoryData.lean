import DiagnoseHistory
namespace Envelope
namespace Duel
open Winners Copies
variable {H G : Row} {I : Nat → Prop} {w ids left right : Word} {T U : Table}
  {B i j x y c n : Nat}

namespace Data

def visible (ids : Word) (x : Nat) := x ∈ ids

def restrict (targets : Word) (T : Table) : Table :=
  fun x i => if i ∈ targets then T x i else none

def row (ids targets : Word) (T : Table) : Row := fun x i n =>
  x ∈ ids ∧ restrict targets T x i = some n

def cutoff (ids left right : Word) := (0 :: (ids ++ left ++ right)).max (by simp) + 1

def run (ids left right : Word) (T U : Table) :=
  diagnose (restrict left T) (restrict right U) ids left right

variable {targets : Word}

theorem valid : Valid (row ids targets T) (visible ids) (restrict targets T) := by
  constructor
  · intro x m i
    change x ∈ ids at m
    simp [Reach,row,m,Option.isSome_iff_exists]
  intro x _ i t
  have e := (shortest t).1.2
  rw [e]
  rfl

theorem listedData : Listed (visible ids) (row ids targets T) ids targets := by
  refine ⟨fun _ => Iff.rfl,fun w _ l i h => ?_⟩
  obtain ⟨x,m⟩ := List.exists_mem_of_ne_nil w (by intro e;subst w;simp at l)
  obtain ⟨n,_,p⟩ := h x m
  by_cases t : i ∈ targets
  · exact t
  simp [restrict,t] at p

theorem bounded (s : targets = left ∨ targets = right) :
    Bound (visible ids) (row ids targets T) (cutoff ids left right) := by
  constructor
  · intro x m
    have p : x ∈ ids := m
    exact Nat.lt_succ_of_le (List.le_max_of_mem (by simp [p]))
  intro x i n t
  have r : i ∈ targets := by
    by_cases m : i ∈ targets
    · exact m
    simp [row,restrict,m] at t
  refine ⟨t.1,Nat.lt_succ_of_le (List.le_max_of_mem ?_)⟩
  rcases s with rfl|rfl <;> simp [r]

theorem runLaw :
    run ids left right T U = none ↔
      Substitutable (visible ids) (row ids left T) (row ids right U) :=
  diagnoseLaw valid valid listedData listedData (bounded (.inl rfl)) (bounded (.inr rfl))

theorem runCertified {k : Counter} (e : run ids left right T U = some k) :
    Correct (visible ids) (cutoff ids left right) (row ids left T) (row ids right U) k :=
  certified valid valid listedData listedData (bounded (.inl rfl)) (bounded (.inr rfl)) e

#print axioms runLaw
#print axioms runCertified
end Data
end Duel
end Envelope

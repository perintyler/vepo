import HistoryBudget
namespace Envelope
namespace Brief
open Counts Winners Duel
variable {I : Nat → Prop} {H G : Row} {T U : Table} {ids targets u w xs : Word}
  {i j k B : Nat}
variable {asrc bsrc : Word}

open Duel.Data

def run (ids left right : Word) (T U : Table) :=
  diagnose (restrict left T) (restrict right U) ids left right

theorem runLaw :
    run ids asrc bsrc T U = none ↔
    Substitutable (visible ids) (row ids asrc T) (row ids bsrc U) :=
  shortLaw valid valid listedData listedData (bounded (.inl rfl)) (bounded (.inr rfl))

theorem runCertified {c : Counter} (e : run ids asrc bsrc T U = some c) :
    Correct (visible ids) (cutoff ids asrc bsrc) (row ids asrc T) (row ids bsrc U) c :=
  certified valid valid listedData listedData (bounded (.inl rfl)) (bounded (.inr rfl)) e

theorem limited (h : ∀ x ∈ ids, ∀ i ∈ targets, (T x i).getD 0 ≤ k) :
    Prices (restrict targets T) ids k := by
  intro x m i
  by_cases p : i ∈ targets
  · simpa [restrict,p] using h x m i p
  simp [restrict,p]

theorem runBudget (l : 2 ≤ k)
    (s : ∀ x ∈ ids, ∀ i ∈ asrc, (T x i).getD 0 ≤ k)
    (t : ∀ x ∈ ids, ∀ i ∈ bsrc, (U x i).getD 0 ≤ k)
    {c : Counter} (e : run ids asrc bsrc T U = some c) : Budget k ids.length c :=
  budget valid valid listedData listedData (limited s) (limited t) l e

#print axioms runLaw
#print axioms runCertified
#print axioms runBudget
end Brief
end Envelope

import EditPlan
namespace Envelope
namespace Atomic
open Edits Winners Duel.Data
variable {T U V A : Table} {ids ts s : Word} {k j x : Nat} {p : Nat → Prop}

def select (T U : Table) (s : Word) : Table :=
  fun x j => if j ∈ s then U x j else T x j

theorem combine (h : Edits.Same ids ts T U) (s : Word) : Edits.Same ids ts T (select T U s) := by
  obtain ⟨r,a⟩ := law.mp h
  apply law.mpr
  constructor
  · intro i c b d
    by_cases z : c ∈ s
    · simpa [Reach,row,Duel.Data.restrict,select,z] using r i c b d
    simp [Reach,row,Duel.Data.restrict,select,z]
  apply Cells.columnTest.mpr
  intro c
  by_cases z : c ∈ s
  · exact Cells.replace (Cells.columnTest.mp a c)
      (fun i n => by simp [row,Duel.Data.restrict,select,z])
  exact Cells.replace (Cells.columnTest.mp (law.mp (Edits.refl ids ts T)).2 c)
    (fun i n => by simp [row,Duel.Data.restrict,select,z])

inductive Road (ids ts : Word) (k : Nat) (p : Nat → Prop) : Table → Table → Prop where
  | base {T U : Table} : Agree ids ts T U → Road ids ts k p T U
  | step {T U : Table} : Edits.Same ids ts T U → hamming ids ts T U ≤ k →
      (∀ c ∈ diffs ids ts T U, p c.2) → Road ids ts k p T U
  | join {T U V : Table} : Road ids ts k p T U → Road ids ts k p U V → Road ids ts k p T V

abbrev Linked (ids ts : Word) (k : Nat) := Road ids ts k (fun _ => True)

theorem endpoints (w : Road ids ts k p T U) : Edits.Same ids ts T U := by
  induction w with
  | base a => exact sameAgree a
  | step a _ _ => exact a
  | join _ _ a b => exact Edits.trans a b

theorem relax (w : Road ids ts k p T U) : Linked ids ts k T U := by
  induction w with
  | base a => exact .base a
  | step a b _ => exact .step a b (by simp)
  | join _ _ a b => exact .join a b

theorem restrictDiff {c : Cell}
    (d : c ∈ diffs ids ts (select A T [j]) (select A U [j])) :
    c ∈ diffs ids ts T U ∧ c.2=j := by
  obtain ⟨b,n⟩ := diffLaw.mp d
  by_cases e : c.2=j
  · exact ⟨diffLaw.mpr ⟨b,by simpa [Edits.get,select,e] using n⟩,e⟩
  simp [Edits.get,select,e] at n

theorem project (w : Road ids ts k p T U) (a : Edits.Same ids ts A T) (j : Nat) :
    Road ids ts k (· = j) (select A T [j]) (select A U [j]) := by
  induction w with
  | base e =>
    exact .base (fun _ m => by simp [Edits.get,select]; split <;> first | exact e _ m | rfl)
  | step h l _ =>
    refine .step (Edits.trans (Edits.symm (combine a _)) (combine (Edits.trans a h) _))
      (Nat.le_trans ?_ l) (fun _ d => (restrictDiff d).2)
    exact (distinct _).length_le_of_subset (fun _ d => (restrictDiff d).1)
  | join r _ f g => exact .join (f a) (g (Edits.trans a (endpoints r)))

#print axioms project
end Atomic
end Envelope

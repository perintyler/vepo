import CutColumns
namespace Multilinear
namespace Cut
open Staircase Shared.Profiles.Linear
variable {p q n k d : Nat} {x y s t : Word} {f g : Signal} {fs : List Signal}

def bound (p q d : Nat) := price size size (cube p) (cube q) d

theorem upperBound (h : degreeLE (p+q) d f) : width p q f (bound p q d) :=
  changeBasis.mpr (Staircase.upper ((support _ _ _ _).mp h))

def flatten (p : Nat) (M : Mat) : Signal := fun s => M (s.take p) (s.drop p)

theorem entry (M : Mat) (a : x∈cube p) (y : Word) :
    table (flatten p M) x y=M x y := by
  unfold table flatten
  rw [← member.mp a,List.take_left,List.drop_left]

theorem restore (M : Mat) : cost (cube p) (cube q) M k ↔ width p q (flatten p M) k := by
  constructor
  · rintro ⟨fs,v,h⟩
    refine ⟨_,v,?_⟩
    intro y m
    obtain ⟨u,a,g⟩ := h y m
    exact ⟨u,a,fun x l => (g x l).trans (entry M l y).symm⟩
  rintro ⟨fs,v,h⟩
  refine ⟨_,v,?_⟩
  intro y m
  obtain ⟨u,a,g⟩ := h y m
  exact ⟨u,a,fun x l => (g x l).trans (entry M l y)⟩

theorem sharpBound (p q d : Nat) :
    ∃ f, degreeLE (p+q) d f ∧ ∀ k, width p q f k ↔ bound p q d≤k := by
  obtain ⟨M,v,h⟩ := Staircase.sharp (distinct p) (distinct q) d size size
  refine ⟨evaluate (flatten p M),(support _ _ _ _).mpr ?_,?_⟩
  · rw [identity]
    intro x l y r u
    rw [entry M l]
    exact v x l y r u
  intro k
  rw [changeBasis,identity,← restore]
  exact h _

theorem allTables : (∀ f, degreeLE (p+q) d f → width p q f k) ↔ bound p q d≤k := by
  constructor
  · intro h
    obtain ⟨u,v,z⟩ := sharpBound p q d
    exact (z _).mp (h u v)
  intro h f g
  obtain ⟨fs,l,a⟩ := upperBound (p:=p) (q:=q) g
  exact ⟨fs,Nat.le_trans l h,a⟩

#print axioms allTables
#print axioms sharpBound
end Cut
end Multilinear

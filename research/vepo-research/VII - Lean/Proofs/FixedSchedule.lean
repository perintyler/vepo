import FixedAdjust
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

namespace Geometry
open Duel.Data
variable {ids : Word} {T U : Winners.Table}
namespace Fixed
variable {k : Nat}
variable {z : Nat}

def Diff (E F : Graph) (c : Nat × Nat) := ¬(E c.1 c.2 ↔ F c.1 c.2)

def Flip (E G : Graph) (c : Nat × Nat) :=
  Diff E G c ∧ ∀ d, d≠c → (E d.1 d.2 ↔ G d.1 d.2)

def Eligible (ids : Word) (B : Nat) (T : Winners.Table) (P : Graph → Prop) (E : Graph) :=
  Real ids B T E ∧ P E

inductive Schedule (ids : Word) (B : Nat) (T : Winners.Table) (P : Graph → Prop) :
    Graph → Graph → List (Nat × Nat) → Prop
  | done {E : Graph} : Eligible ids B T P E → Schedule ids B T P E E []
  | step {E G F : Graph} {c : Nat × Nat} {ds : List (Nat × Nat)} :
      Eligible ids B T P E → Flip E G c → Schedule ids B T P G F ds →
      Schedule ids B T P E F (c::ds)

variable {P : Graph → Prop} {ds : List (Nat × Nat)}

theorem start (p : Schedule ids B T P E F ds) : Eligible ids B T P E := by
  cases p with
  | done a => exact a
  | step a => exact a

theorem compulsory (p : Schedule ids B T P E F ds) (c) (d : Diff E F c) : c∈ds := by
  induction p with
  | done => exact False.elim (d Iff.rfl)
  | @step E G F r ds a u _ ih =>
    by_cases e : c=r
    · simp [e]
    exact List.mem_cons_of_mem _ (ih (fun z => d ((u.2 _ e).trans z)))

theorem substitute (a : Real ids B T E) (b : Real ids B T F) :
    Substitutable (visible ids) (Rewire.row (visible ids) E) (Rewire.row (visible ids) F) := by
  have h := necessary a.1.1 a.2
  have g : Bound (visible ids) (input ids B T) B := by
    refine ⟨h.inside,fun _ _ _ v => ⟨(dataLaw.mp v).1,(dataLaw.mp v).2.1⟩⟩
  have s := (full g (cut a.1) (unitsInput h) (units _ _)).mp (tableSame a)
  have t := (full g (cut b.1) (unitsInput h) (units _ _)).mp (tableSame b)
  apply (full (cut a.1) (cut b.1) (units _ _) (units _ _)).mpr
  exact fun w o l j k => (s w o l j k).symm.trans (t w o l j k)

theorem toggles (p : Schedule ids B T P E F ds) : Toggles (visible ids) B P E F := by
  induction p with
  | done a => exact .stay a.1.1 a.2
  | @step E G F c ds a u r ih =>
    obtain ⟨x,y⟩ := c
    have b := start r
    refine .join (.move (y:=x) (z:=y) a.1.1 b.1.1 a.2 b.2 ?_ ?_ ?_ (substitute a.1 b.1)) ih
    · rintro rfl;exact u.1 Iff.rfl
    · intro i h j
      exact u.2 (i,j) (by simp [h])
    intro j h
    exact u.2 (x,j) (by simp [h])

#print axioms compulsory
#print axioms toggles
end Fixed
end Geometry
end Rewire
end Envelope

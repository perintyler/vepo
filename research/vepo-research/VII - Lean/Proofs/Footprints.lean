import Groups
import Shift
namespace Groups
namespace Footprints
open Shared Receipts Receipts.Policy
variable {G X : Type}

def lossAt (g : G) (x : X) : Mask (G × X) := fun p => p.1=g ∧ p.2 ≠ x

def plus (g : G) (a : List X) (R : Family (G × X)) : Family (G × X) :=
  fun f => (∃ x ∈ a, f=lossAt g x) ∨ R f

def Fresh (g : G) (R : Family (G × X)) := ∀ f, R f → ∀ x, ¬ f (g,x)

inductive Shape : List Nat → Family (G × X) → Prop
  | nil : Shape [] (fun _ => False)
  | cons {xs R} (g : G) (a : List X) : a.Nodup → Fresh g R →
      Shape xs R → Shape (a.length::xs) (plus g a R)

variable {g : G} {x y : X} {a : List X} {R : Family (G × X)} {xs : List Nat}
  {t : Mask (G × X)}

theorem localClear :
    Clear t (lossAt g x) ↔ ∀ y, t (g,y) → y=x := by
  constructor
  · exact fun h y e => Classical.byContradiction fun ne => h _ e ⟨rfl,ne⟩
  · rintro h ⟨i,y⟩ m ⟨rfl,z⟩
    exact z (h y m)

theorem inject (e : lossAt g x = lossAt g y) : x=y := by
  apply Classical.byContradiction
  intro z
  have p : lossAt g y (g,x) := ⟨rfl,z⟩
  rw [← e] at p
  exact p.2 rfl

theorem vacant (p : Shape xs R) (z : xs.sum=0) : ∀ f, ¬ R f := by
  induction p with
  | nil => exact fun _ e => e
  | cons g a _ _ _ ih =>
    rw [List.sum_cons] at z
    have : a=[] := List.eq_nil_of_length_eq_zero (by omega)
    subst a
    simpa [plus] using ih (by omega)

theorem populated (p : Shape xs R) (z : xs.sum>0) : ∃ f, R f := by
  induction p with
  | nil => simp at z
  | cons g a _ _ _ ih =>
    rw [List.sum_cons] at z
    by_cases e : a=[]
    · subst a
      simpa [plus] using ih (by simpa using z)
    · obtain ⟨i,m⟩ := List.exists_mem_of_ne_nil a e
      exact ⟨_,Or.inl ⟨i,m,rfl⟩⟩

theorem small (p : Shape xs R) (z : xs.sum≤1) : one R := by
  induction p with
  | nil => exact fun _ _ e => False.elim e
  | cons g a _ _ q ih =>
    rw [List.sum_cons] at z
    cases a with
    | nil => simpa [one,plus] using ih (by simpa using z)
    | cons x as =>
      rw [List.length_cons] at z
      have e : as=[] := List.eq_nil_of_length_eq_zero (by omega)
      subst as
      have v := vacant q (by omega)
      simp [one,plus,v]

theorem few (two : ∀ x : X, ∃ y, y ≠ x) (p : Shape xs R) (z : one R) : xs.sum≤1 := by
  induction p with
  | nil => simp
  | @cons xs R g a nd f q ih =>
    rw [List.sum_cons]
    cases a with
    | nil => exact Nat.zero_add _ ▸ ih (fun _ _ u v => z _ _ (Or.inr u) (Or.inr v))
    | cons x as =>
      have notTail : ¬ xs.sum>0 := by
        intro e
        obtain ⟨r,m⟩ := populated q e
        obtain ⟨y,t⟩ := two x
        have a := z (lossAt g x) r (Or.inl ⟨x,by simp,rfl⟩) (Or.inr m)
        exact f _ m y (a ▸ (show lossAt g x (g,y) from ⟨rfl,t⟩))
      cases as with
      | nil => simp; omega
      | cons y ys =>
        have e := inject (z (lossAt g x) (lossAt g y)
          (Or.inl ⟨x,by simp,rfl⟩) (Or.inl ⟨y,by simp,rfl⟩))
        subst y
        simp at nd

end Footprints
end Groups

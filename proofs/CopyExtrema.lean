import CopyObjective
namespace CutModel
namespace Transport
open Allocation Records

def sign (v w : Volume) : Bits := fun i => decide (v i≤w i)
def drift (vs : List Nat) (v w : Volume) := mass w allOn vs-mass v allOn vs
def gap (vs : List Nat) (v w : Volume) (x : Bits) :=
  2*(mass w x vs-mass v x vs)-drift vs v w

theorem each (v w : Int) (x : Bool) :
    let a := max (v-w) (w-v)
    let f := fun b => 2*(part b w-part b v)-(w-v)
    f (decide (v≤w))=a ∧ f (decide (w≤v))= -a ∧ -a≤f x ∧ f x≤a := by
  rcases Int.lt_trichotomy v w with h|h|h
  · have p : ¬w≤v := by omega
    cases x <;> simp [part,p,Int.le_of_lt h] <;> omega
  · subst w
    cases x <;> simp [part]
  have p : ¬v≤w := by omega
  cases x <;> simp [part,p,Int.le_of_lt h] <;> omega

theorem ends (vs : List Nat) (v w : Volume) (x : Bits) :
    gap vs v w (sign v w)=distance vs v w ∧ gap vs v w (sign w v)= -distance vs v w ∧
    -distance vs v w≤gap vs v w x ∧ gap vs v w x≤distance vs v w := by
  induction vs with
  | nil => exact ⟨rfl,rfl,Int.le_refl _,Int.le_refl _⟩
  | cons i is ih =>
    have h := each (v i) (w i) (x i)
    have z (k : Int) : part (allOn i) k=k := rfl
    simp only [gap,drift,mass,distance,z,sign] at ih ⊢
    simp only at h
    omega

#print axioms ends
end Transport
end CutModel

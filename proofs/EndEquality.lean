import EndMirror
namespace EndTrim
open scoped Classical
variable {X : Type} {R : X → Nat → Nat → Prop} {x : X} {i j a b : Nat}

variable {d h k n : Nat} {ms ns : List Bool} {w u v : Word}

theorem subsetCross (h : Both R a b x) : Cross R a b x :=
  ⟨⟨_,_,Nat.zero_le _,Nat.le_refl _,h.1⟩,
    ⟨_,_,Nat.le_refl _,Nat.zero_le _,h.2.1⟩,h.2.2⟩

theorem decompose (R : X → Nat → Nat → Prop) (xs : List X) (a b : Nat) :
    hits xs (Cross R a b) = hits xs (Both R a b) +
      hits xs (fun x => Cross R a b x ∧ ¬Both R a b x) := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    simp only [step,ih]
    by_cases h : Both R a b x
    · simp [h,subsetCross h];omega
    simp [h];omega

theorem equality (R : X → Nat → Nat → Prop) (xs : List X) (a b : Nat) :
    change R xs a b=hits xs (Both R a b) ↔
    hits xs (fun x => Cross R a b x ∧ ¬Both R a b x)=
      hits xs (fun x => Point R x (a+1) (b+1)) := by
  rw [identity,decompose]
  omega

#print axioms equality
end EndTrim

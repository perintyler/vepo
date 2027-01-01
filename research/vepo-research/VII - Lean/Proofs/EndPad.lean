import EndEmits
namespace EndTrim
open scoped Classical
variable {X : Type} {R : X → Nat → Nat → Prop} {x : X} {i j a b : Nat}

variable {d h k n : Nat} {ms ns : List Bool} {w u v : Word}

def pad (a : Nat) := List.replicate a false

theorem padPlus (i j : Nat) : pad i ++ pad j=pad (i+j) := by
  simp [pad]

theorem zeroLaw : Emits (pad a) i w ↔ i≤a ∧ w=pad (2*a-i) := by
  induction a generalizing i w with
  | zero =>
    constructor
    · intro e
      cases e
      exact ⟨Nat.le_refl _,rfl⟩
    rintro ⟨m,rfl⟩
    rw [Nat.eq_zero_of_le_zero m]
    exact .nil
  | succ a ih =>
    rw [show pad (a+1)=false::pad a from List.replicate_succ]
    constructor
    · intro e
      cases e with
      | short h =>
        obtain ⟨u,rfl⟩ := ih.mp h
        rename_i j
        rw [show 2*(a+1)-(j+1)=2*a-j+1 by omega]
        exact ⟨by omega,List.replicate_succ.symm⟩
      | long h =>
        obtain ⟨u,rfl⟩ := ih.mp h
        rw [show 2*(a+1)-i=2*a-i+1+1 by omega]
        simp [pad,List.replicate_succ];omega
    rintro ⟨m,rfl⟩
    cases i with
    | zero =>
      rw [show 2*(a+1)-0=2*a-0+1+1 by omega]
      exact .long (ih.mpr ⟨Nat.zero_le _,rfl⟩)
    | succ i =>
      rw [show 2*(a+1)-(i+1)=2*a-i+1 by omega]
      exact .short (ih.mpr ⟨by omega,rfl⟩)

#print axioms zeroLaw
end EndTrim

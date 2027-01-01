import PaddingSum
namespace Comparator
namespace Search
namespace Padding
open Transcript
variable {X Y Q R : Type} {k n e : Nat}

def bit : Oracle (Level 1) (Level 1) := compareAt

theorem certificateOne : costs bit 1 1 := by
  intro qs h
  cases qs with
  | nil =>
    have u : extendsRow bit 1 0 := by
      intro q
      simp [bit,compareAt]
    have := h.2 0 u (by simp)
    contradiction
  | cons => simp

theorem askOne : can bit 1 := by
  refine ⟨.ask 1 fun r => .stop (if r then 0 else 1),?_⟩
  intro x
  refine ⟨?_,Nat.le_refl _⟩
  simp [readout,bit,compareAt]
  split <;> apply Fin.ext <;> simp <;> omega

theorem binary (ds : List Nat) (k : Nat) :
    can (answer (1::ds)) k ↔ 1≤k ∧ can (answer ds) (k-1) := by
  have : Nonempty (Grid ds) := ⟨origin ds⟩
  have a : ∀ x, bit x 0=true := by
    intro x
    simp [bit,compareAt,x.isLt]
  exact exactSum a (alwaysTrue (ds:=ds)) certificateOne askOne

theorem extend (ds : List Nat) (n k : Nat) :
    can (answer (List.replicate n 1 ++ ds)) k ↔ n≤k ∧ can (answer ds) (k-n) := by
  induction n generalizing k with
  | zero => simp
  | succ n ih =>
    rw [List.replicate_succ,List.cons_append,binary,ih,Nat.sub_sub,Nat.add_comm 1 n]
    constructor
    · rintro ⟨h,l,g⟩
      exact ⟨by omega,g⟩
    rintro ⟨h,g⟩
    exact ⟨by omega,by omega,g⟩

theorem paddedCube (n k : Nat) :
    (∃ t, solves (List.replicate n 1 ++ [4,4,4]) t k) ↔ n+8≤k := by
  change can _ _ ↔ _
  rw [extend,show can (answer [4,4,4]) (k-n) ↔ 8≤k-n from Cube.price]
  omega

#print axioms extend
#print axioms paddedCube
end Padding
end Search
end Comparator

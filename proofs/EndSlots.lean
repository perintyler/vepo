import EndCube
namespace EndTrim
open scoped Classical
variable {X : Type} {R : X → Nat → Nat → Prop} {x : X} {i j a b : Nat}

variable {d h k n : Nat} {ms ns : List Bool} {w u v : Word}

def slots : Word → List Nat
  | [] => []
  | false::m => (slots m).map Nat.succ
  | true::m => 0::(slots m).map Nat.succ

theorem slotLaw : i∈slots w ↔ w[i]?=some true := by
  induction w generalizing i with
  | nil => simp [slots]
  | cons b w ih =>
    cases b <;> cases i <;> simp [slots,ih]

theorem slotSize (w : Word) : (slots w).length=w.count true := by
  induction w with
  | nil => rfl
  | cons b w ih => cases b <;> simp [slots,ih]

theorem slotUnique (w : Word) : (slots w).Nodup := by
  induction w with
  | nil => exact List.nodup_nil
  | cons b w ih =>
    have e : ((slots w).map Nat.succ).Nodup :=
      List.Pairwise.map _ (fun i j h z => h (Nat.succ.inj z)) ih
    cases b
    · exact e
    exact List.nodup_cons.mpr ⟨by simp,e⟩

theorem common : i∈slots (meet u v) ↔ i∈slots u ∧ i∈slots v := by
  induction u generalizing i v with
  | nil => simp [meet,slots]
  | cons a u ih =>
    cases v with
    | nil => simp [meet,slots]
    | cons b v =>
      cases a <;> cases b <;> cases i <;> simp [meet,slots,ih]

#print axioms common
end EndTrim

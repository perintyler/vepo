import EndError
namespace EndTrim
open scoped Classical
variable {X : Type} {R : X → Nat → Nat → Prop} {x : X} {i j a b : Nat}

variable {d h k n : Nat} {ms ns : List Bool} {w u v : Word}

def survivors (w : Word) (n : Nat) :=
  (slots w).filter fun i => decide (∃ j∈slots w, i=n+j)

def breaks (w : Word) (n : Nat) :=
  (slots w).filter fun i => !(decide (∃ j∈slots w, i=n+j))

theorem survivorsLaw : i∈survivors w n ↔ i∈slots (meet (w++pad n) (pad n++w)) := by
  simp [survivors,common,slotAppend,zeroSlot,show (pad n).length=n by simp [pad]]

theorem chainLoss (w : Word) (n : Nat) :
    (meet (w++pad n) (pad n++w)).count true + (breaks w n).length=w.count true := by
  let M := slots (meet (w++pad n) (pad n++w))
  have sub : M⊆survivors w n := fun _ h => survivorsLaw.mpr h
  have inv : survivors w n⊆M := fun _ h => survivorsLaw.mp h
  have d : (survivors w n).Nodup := List.Pairwise.filter _ (slotUnique _)
  have e : M.length=(survivors w n).length :=
    Nat.le_antisymm ((slotUnique _).length_le_of_subset sub) (d.length_le_of_subset inv)
  rw [← slotSize,← slotSize w,e]
  have hz (xs : List Nat) (p : Nat → Bool) :
      (xs.filter p).length+(xs.filter (fun i => !(p i))).length=xs.length := by
    induction xs with
    | nil => rfl
    | cons x xs ih => cases h : p x <;> simp [h] <;> omega
  exact hz (slots w) (fun i => decide (∃ j∈slots w, i=n+j))

theorem costAt (p : Pattern ms d w) (n : Nat) :
    (meet (w++pad n) (pad n++w)).count true + (breaks w n).length=ms.count true :=
  (chainLoss w n).trans (dimension p)

#print axioms costAt
end EndTrim

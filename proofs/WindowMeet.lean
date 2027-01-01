import WindowMask
namespace EndTrim
namespace Layers
namespace Window
open Graph Tags
open scoped Classical
variable {m n g q x y i j k l : Nat} {xs ys : List Nat}
variable {G : Nat → Nat → Prop}

variable {ms w u v : Word} {r s D K P : Nat} {A : Nat → Prop}

def combine (ms : Word) (q : Nat) : List Nat → Word
  | [] => mask ms q 0
  | i::xs => meet (mask ms q i) (combine ms q xs)

def fits (q : Nat) (xs : List Nat) := ∀ i∈xs, i≤q

theorem combineSize (h : fits q xs) : (combine ms q xs).length=size ms q := by
  induction xs with
  | nil => exact maskSize (Nat.zero_le _)
  | cons i xs ih =>
    have e := maskSize (ms:=ms) (h i List.mem_cons_self)
    have t := ih (fun j y => h j (List.mem_cons_of_mem i y))
    rw [combine,meetSize (e.trans t.symm),e]

theorem combineLaw (h : fits q xs) :
    Below w (combine ms q xs) ↔ atShift ms q 0 w ∧ ∀ i∈xs, atShift ms q i w := by
  induction xs with
  | nil => simp [combine,maskLaw (Nat.zero_le q)]
  | cons i xs ih =>
    have a := h i List.mem_cons_self
    have b : fits q xs := fun j y => h j (List.mem_cons_of_mem i y)
    have e := (maskSize (ms:=ms) a).trans (combineSize b).symm
    rw [combine,meetBelow e,← maskLaw a,ih b,List.forall_mem_cons]
    exact and_left_comm

theorem combineSlots : x∈slots (combine ms q xs) ↔ ∀ i∈0::xs, x∈slots (mask ms q i) := by
  induction xs with
  | nil => simp [combine]
  | cons i xs ih =>
    rw [combine,common,ih]
    simp only [List.forall_mem_cons]
    exact and_left_comm

#print axioms combineLaw
end Window
end Layers
end EndTrim

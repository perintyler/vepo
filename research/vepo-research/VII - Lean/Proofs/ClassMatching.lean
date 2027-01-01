import ClassDecoder
namespace Envelope
namespace Classes
open PairOracle FixedLoss
variable {Q R α : Type} {m a b i j k n : Nat} {ps : List Pair} {xs ys : Word} {F : Nat → α}

def Inside (m : Nat) (xs : Word) := ∀ i ∈ xs, Scalar.privateID m i
def Work (m : Nat) (F : Nat → α) (xs : Word) (ps : List Pair) :=
  ∀ i ∈ xs, ∀ j ∈ xs, F i≠F j → 2 ≤ gap (oracle m i) (oracle m j) ps
def Live (m : Nat) (F : Nat → α) (xs : Word) (ps : List Pair) :=
  Cover xs 1 ps ∧ Work m F xs ps

def delete (xs : Word) (i j : Nat) := (xs.erase i).erase j

theorem rest (d : xs.Nodup) : a ∈ delete xs i j ↔ a≠j ∧ a≠i ∧ a ∈ xs := by
  rw [delete,(d.erase i).mem_erase_iff,d.mem_erase_iff]

theorem length (d : xs.Nodup) (p : i ∈ xs) (q : j ∈ xs) (u : i≠j) :
    (delete xs i j).length+2=xs.length := by
  have y := d.mem_erase_iff.mpr ⟨Ne.symm u,q⟩
  have l := List.length_pos_of_mem y
  rw [delete,List.length_erase_of_mem y,List.length_erase_of_mem p]
  rw [List.length_erase_of_mem p] at l
  omega

inductive Matching (F : Nat → α) : Word → Nat → Prop
  | stop {xs : Word} : Matching F xs 0
  | step {xs : Word} {i j k : Nat} : i ∈ xs → j ∈ xs → i≠j → F i=F j →
      Matching F (delete xs i j) k → Matching F xs (k+1)

def packed (n k : Nat) := k+(2*(n-2*k)+2)/3

theorem limit (h : Matching F xs k) (d : xs.Nodup) : 2*k≤xs.length := by
  induction h with
  | stop => omega
  | step p q u _ _ ih =>
    have := ih ((d.erase _).erase _)
    have := length d p q u
    omega

theorem combine (s : Inside m xs) (t : Inside m ys)
    (u : Live m F xs ps) {qs : List Pair} (v : Live m F ys qs) :
    Live m F (xs++ys) (ps++qs) := by
  constructor
  · intro i r
    rw [add]
    rcases List.mem_append.mp r with h|h
    · exact Nat.le_trans (u.1 _ h) (Nat.le_add_right _ _)
    exact Nat.le_trans (v.1 _ h) (Nat.le_add_left _ _)
  intro i x j y g
  have z : i≠j := by grind
  rw [Guaranteed.plus]
  rcases List.mem_append.mp x with l|l <;> rcases List.mem_append.mp y with r|r
  · exact Nat.le_trans (u.2 _ l _ r g) (Nat.le_add_right _ _)
  · rw [gapSymm _ _ qs]
    exact Nat.add_le_add (Nat.le_trans (u.1 _ l) (upper _ (s _ l) z))
      (Nat.le_trans (v.1 _ r) (upper _ (t _ r) (Ne.symm z)))
  · rw [gapSymm _ _ ps]
    exact Nat.add_le_add (Nat.le_trans (u.1 _ r) (upper _ (s _ r) (Ne.symm z)))
      (Nat.le_trans (v.1 _ l) (upper _ (t _ l) z))
  exact Nat.le_trans (v.2 _ l _ r g) (Nat.le_add_left _ _)

#print axioms limit
end Classes
end Envelope

import GuaranteedBound
namespace Envelope
namespace Guaranteed
open FixedLoss PairOracle
variable {Q R : Type} {m a b i j n k : Nat} {ps : List Pair} {xs : Word}

def Good (m : Nat) (xs : Word) (ps : List Pair) :=
  Cover xs 1 ps ∧ ∀ i ∈ xs, ∀ j ∈ xs, i≠j →
    2 ≤ gap (oracle m i) (oracle m j) ps

theorem plus {R Q : Type} (f g : Q → R) (us vs : List Q) :
    gap f g (us++vs) = gap f g us + gap f g vs := by
  induction us with
  | nil => simp [gap]
  | cons u us ih => rw [List.cons_append,gap,gap,ih];omega

theorem combine {ys : Word} {qs : List Pair}
    (s : ∀ i ∈ xs, Scalar.privateID m i)
    (t : ∀ i ∈ ys, Scalar.privateID m i)
    (u : Good m xs ps) (v : Good m ys qs) :
    Good m (xs++ys) (ps++qs) := by
  constructor
  · intro i r
    rw [add]
    rcases List.mem_append.mp r with h|h
    · exact Nat.le_trans (u.1 _ h) (Nat.le_add_right _ _)
    exact Nat.le_trans (v.1 _ h) (Nat.le_add_left _ _)
  intro i x j y z
  rw [plus]
  rcases List.mem_append.mp x with l|l <;> rcases List.mem_append.mp y with r|r
  · exact Nat.le_trans (u.2 _ l _ r z) (Nat.le_add_right _ _)
  · rw [gapSymm _ _ qs]
    exact Nat.add_le_add (Nat.le_trans (u.1 _ l) (upper _ (s _ l) z))
      (Nat.le_trans (v.1 _ r) (upper _ (t _ r) (Ne.symm z)))
  · rw [gapSymm _ _ ps]
    exact Nat.add_le_add (Nat.le_trans (u.1 _ r) (upper _ (s _ r) (Ne.symm z)))
      (Nat.le_trans (v.1 _ l) (upper _ (t _ l) z))
  exact Nat.le_trans (v.2 _ l _ r z) (Nat.le_add_left _ _)

theorem one (m i : Nat) : Good m [i] [(i,i)] := by
  simp [Good,Cover,hits]

theorem triple (x y z : Nat) (s : ∀ i ∈ [x,y,z], Scalar.privateID m i) :
    Good m [x,y,z] [(x,y),(x,z)] := by
  constructor
  · intro i t
    simp only [hits]
    simp at t
    grind
  intro i l j r h
  have f {a b} (g : i=a ∨ i=b ∨ j=a ∨ j=b) :
      oracle m i (a,b) ≠ oracle m j (a,b) := by
    obtain ⟨v,u⟩ := s i l
    obtain ⟨w,t⟩ := s j r
    simp [oracle,bit]
    grind
  simp at l r
  have p := f (a:=x) (b:=y) (by grind)
  have q := f (a:=x) (b:=z) (by grind)
  simp [gap,p,q]

#print axioms triple
end Guaranteed
end Envelope

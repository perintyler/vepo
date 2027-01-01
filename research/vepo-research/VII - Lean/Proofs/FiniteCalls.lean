import CapacityLaw
namespace Groups
namespace Footprints
open Shared Receipts Receipts.Policy

/-- The full finite product, including the no-loss possibility. -/
def GridCost (g d n : Nat) : Prop :=
  ∃ tree : Tree (Fin g × Fin d) n,
    Exact (withNone (family (List.finRange g) (List.finRange d))) id tree

theorem positiveCalls {g d} (a : 0<g) (b : 0<d) : ¬ GridCost g d 0 := by
  rintro ⟨tree,p⟩
  cases tree
  have q := terminal.mp ((exactWorks _).mp p (fun _ => false))
  rw [Solve] at q
  have r := q.2 nilMask (.inr rfl) (⟨0,a⟩,⟨0,b⟩) (by simp [nilMask])
  simp [seen,nilMask] at r

theorem crossingLaw {g d} (a : 0<g) (b : 2≤d) (n : Nat) :
    GridCost g d n ↔ 0<n ∧ g≤u (n-1) (d-1) := by
  cases n with
  | zero => simp [positiveCalls a (by omega : 0<d)]
  | succ n =>
    have two : ∀ x : Fin d, ∃ y, y≠x := by
      intro x
      by_cases c : x.val=0
      · exact ⟨⟨1,by omega⟩,by intro h; have := congrArg Fin.val h; simp at this; omega⟩
      · exact ⟨⟨0,by omega⟩,by intro h; have := congrArg Fin.val h; simp at this; omega⟩
    have v : 1<g*d := Nat.lt_of_lt_of_le (by decide : 1<1*2) (Nat.mul_le_mul a b)
    unfold GridCost
    rw [calls (i:=d-1) (List.nodup_finRange g) (List.nodup_finRange d) two
      (by simpa using v) (by rw [List.length_finRange]; omega)]
    simp

theorem largeGrid (n : Nat) : GridCost (2^121) 128 n ↔ 165≤n := by
  rw [crossingLaw (by decide) (by decide)]
  constructor
  · rintro ⟨_,f⟩
    by_cases z : n-1≤163
    · have a : 2^121 ≤ u 163 127 := Nat.le_trans f (taller z 127)
      have := frontier.1
      omega
    omega
  · intro b
    exact ⟨by omega, Nat.le_trans frontier.2 (taller (by omega) _)⟩

#print axioms crossingLaw
#print axioms largeGrid
end Footprints
end Groups

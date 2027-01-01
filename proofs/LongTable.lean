import ForcedCounts
import Columns
namespace Envelope
namespace Length
open Copies
variable {I : Nat → Prop} {H G : Row} {E : Extension} {B d k m i j n : Nat} {w : Word}

theorem seedForced (k d : Nat) : Forced k d (seed k d) := by
  induction d with
  | zero => simp [Forced]
  | succ d ih =>
    intro j m
    have a : tally (seed k (d+1)) j = tally (seed k d) j := by
      simp [tally,seed,show ¬d<j by omega]
    rw [a,seed,List.count_append,List.count_replicate]
    by_cases e : d=j
    · subst j
      rw [tallyAll (seedOver k d),seedSize]
      simp;omega
    have := ih j (by omega)
    omega

theorem occurs (h : Forced k d w) (i : Nat) (m : i<d) : i ∈ w :=
  List.count_pos_iff.mp (Nat.lt_of_le_of_lt (Nat.zero_le _) (h i m))

def price (k j i : Nat) := if i<j then 1 else if i=j then k+2 else k+1

def row (k d : Nat) : Row := fun x c n =>
  x<d ∧ ((x=c ∧ n=0) ∨ (c=2*d ∧ n=k+1) ∨
    ∃ j, j<d ∧ c=d+j ∧ n=price k j x)

def dropped (k d : Nat) := retain (· ≠ 2*d) (row k d)

theorem cap (k d : Nat) : Bound (· < d) (row k d) (2*d+1) := by
  refine ⟨fun _ h => by omega,?_⟩
  rintro x c n ⟨a,(⟨e,_⟩|⟨e,_⟩|⟨j,b,e,_⟩)⟩ <;> exact ⟨a,by omega⟩

theorem otherCap (k d : Nat) : Bound (· < d) (dropped k d) (2*d+1) :=
  ⟨(cap k d).visible,fun _ _ _ t => (cap k d).row _ _ _ t.2⟩

theorem metric (k d : Nat) : UnitRows (· < d) (row k d) ∧
    UnitRows (· < d) (dropped k d) ∧
    ∀ x c n, row k d x c n → n ≤ k+2 := by
  have f : UnitRows (· < d) (row k d) := by
    refine ⟨fun x m => ⟨m,.inl ⟨rfl,rfl⟩⟩,?_⟩
    rintro _ _ ⟨_,(⟨e,_⟩|⟨_,a⟩|⟨_,_,_,a⟩)⟩
    · exact e
    · omega
    unfold price at a;grind
  refine ⟨f,⟨fun x m => ⟨by omega,f.refl x m⟩,fun _ _ t => f.zero _ _ t.2⟩,?_⟩
  rintro x c n ⟨_,(⟨_,a⟩|⟨_,a⟩|⟨_,_,_,a⟩)⟩
  · omega
  · omega
  unfold price at a;grind

#print axioms seedForced
#print axioms metric
end Length
end Envelope

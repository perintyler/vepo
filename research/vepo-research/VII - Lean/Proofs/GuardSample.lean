import GuardScore
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace PairwiseCost
open Unary Alternating
variable {vs : List Nat} {f : Energy} {i j : Nat} {x y : Bits} {ss : List Site}

variable {D : SetList} {v s : Bits}

namespace Adaptive
namespace Guarded
open Sharp SupportGap Triples.Rewards LeafCount
variable {us : List Nat} {p q : Plan} {n k d : Nat} {g : Energy}

def sample (x : Nat) : Bits := fun i => (column i).testBit x

def output (t x : Nat) : Int := if t.testBit x then 1 else 0

def Agrees (t m : Nat) (f : Energy) :=
  ∀ x, m.testBit x=true → f (sample x)=output t x

theorem agreeChild {t m : Nat} (a : Agrees t m f) (c : m &&& 4294967295=m) (i : Nat) (b : Bool) :
    Agrees t (rows m i b) (fix i b f) := by
  intro x h
  simp only [rows,Nat.testBit_and,Bool.and_eq_true] at h
  have z : (column i).testBit x=b := by
    cases b
    · have y := h.2
      simp only [Bool.false_eq_true,ite_false,Nat.testBit_xor] at y
      have u : (4294967295:Nat).testBit x=true := by
        have r := congrArg (fun k : Nat => k.testBit x) c
        simpa [Nat.testBit_and,h.1] using r
      simp [u] at y
      exact y
    exact h.2
  rw [fix,show setAt (sample x) i b=sample x by rw [← z];exact setSelf _ _]
  exact a x h.1

theorem one {t m : Nat} (a : Agrees t m f) (b : Flat f) : single t m=true := by
  unfold single
  by_cases h : ∃ x, m.testBit x=true ∧ t.testBit x=true
  · obtain ⟨x,u,v⟩ := h
    have e : t &&& m=m := by
      apply Nat.eq_of_testBit_eq
      intro y
      rw [Nat.testBit_and]
      cases g : m.testBit y
      · simp
      have z := b (sample x) (sample y)
      rw [a _ u,a _ g] at z
      cases s : t.testBit y <;> simp [output,v,s] at z ⊢
    simp [e]
  have e : t &&& m=0 := by
    apply Nat.eq_of_testBit_eq
    intro y
    have g : ¬(m.testBit y=true ∧ t.testBit y=true) := fun u => h ⟨y,u⟩
    simp [Nat.testBit_and]
    grind
  simp [e]

#print axioms one
end Guarded
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel

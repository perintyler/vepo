import GuardSample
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

variable {m t : Nat}

theorem nextRow (c : m &&& 4294967295=m) (i : Nat) (b : Bool) :
    rows m i b &&& 4294967295=rows m i b := by
  rw [rows,Nat.and_assoc,Nat.and_comm _ 4294967295,← Nat.and_assoc,c]

def Active (m : Nat) (us : List Nat) :=
  ∀ i, i∉us → ∃ b, ∀ x, m.testBit x=true → sample x i=b

theorem activeChild (a : Active m us) (c : m &&& 4294967295=m) (i : Nat) (b : Bool) :
    Active (rows m i b) (us.erase i) := by
  intro j h
  by_cases e : j=i
  · subst j
    refine ⟨b,fun x p => ?_⟩
    simp only [rows,Nat.testBit_and,Bool.and_eq_true] at p
    cases b
    · have r := congrArg (fun k : Nat => k.testBit x) c
      have u : (4294967295:Nat).testBit x=true := by simpa [Nat.testBit_and,p.1] using r
      have y := p.2
      simpa [sample,Nat.testBit_xor,u] using y
    exact p.2
  obtain ⟨z,t⟩ := a j (fun q => h ((List.mem_erase_of_ne e).mpr q))
  exact ⟨z,fun x p => t _ (Bool.and_eq_true_iff.mp (Nat.testBit_and .. ▸ p)).1⟩

#print axioms activeChild
end Guarded
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel

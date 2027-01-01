import SmallUpper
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
namespace SmallConflict
open Sharp SupportGap Triples.Rewards LeafCount Guarded
variable {us : List Nat} {p q : Plan} {n k d : Nat} {g : Energy}

def SixFront (f : Energy) := ∀ d k, Budget f d k ↔ 3≤d ∧ 6≤k ∨ 4≤d ∧ 5≤k

theorem sixFrontier : SixFront six := by
  intro d k
  constructor
  · rintro ⟨p,h,a,b⟩
    have t : depth p≤3 → 6≤leaves p := by
      intro z
      rw [← testSix]
      exact lowerScore sixSupport h z
    have e : size p+1=leaves p := nodes _
    have := room p
    by_cases q : depth p≤2
    · have := Nat.le_trans (capacity p) (Nat.pow_le_pow_right (by decide) q)
      omega
    omega
  rintro (h|h)
  · exact ⟨shallow,shallowLaw,Nat.le_trans (by decide : depth shallow≤3) h.1,
      Nat.le_trans (by decide : leaves shallow≤6) h.2⟩
  exact ⟨spine,spineLaw,Nat.le_trans (by decide : depth spine≤4) h.1,
    Nat.le_trans (by decide : leaves spine≤5) h.2⟩

theorem giveGap (h : SixFront f) : Gap f 3 5 :=
  ⟨⟨6,(h ..).mpr (by decide)⟩,⟨4,(h ..).mpr (by decide)⟩,by rw [h];decide⟩

#print axioms sixFrontier
end SmallConflict
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel

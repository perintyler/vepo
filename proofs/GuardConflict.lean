import GuardTable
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

theorem conflict (d k : Nat) : Possible table d k ↔ 4≤d ∧ 12≤k ∨ 5≤d ∧ 11≤k := by
  constructor
  · rintro ⟨p,h,b,a⟩
    obtain ⟨v,z⟩ := lower h inputLaw
    have u : 4≤depth p := by
      apply Classical.byContradiction
      intro e
      have w := Nat.le_trans (capacity p)
        (Nat.pow_le_pow_right (by decide) (show depth p≤3 by omega))
      omega
    omega
  intro h
  obtain ⟨⟨p,b,u,w⟩,⟨r,a,z,c⟩⟩ := upper
  rcases h with h|h
  · exact ⟨p,b,by omega,by omega⟩
  exact ⟨r,a,by omega,by omega⟩

#print axioms conflict
end Guarded
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel

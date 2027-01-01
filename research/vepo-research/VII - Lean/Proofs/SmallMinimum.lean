import SmallFile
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

theorem budgets : SixFront (energy goalSix fileSix) := by
  intro d k
  rw [fileLaw,twiceBudget sixSupport 35]
  exact sixFrontier d k

theorem minimum : (labels fileSix).length=6 ∧
    (∀ d k, Reach (energy goalSix fileSix) d k ↔ 3≤d ∧ 6≤k ∨ 4≤d ∧ 5≤k) ∧
    ∀ t ss d k, Gap (energy t ss) d k → 6≤(labels ss).length := by
  have b := (atLeastSix (giveGap budgets)).1
  have u : labels fileSix⊆[0,1,2,3,4,5] :=
    fun _ h => used (List.mem_eraseDups.mp h)
  have z : (labels fileSix).length≤6 := (distinct _).length_le_of_subset u
  exact ⟨by omega,fun d k => reachLaw.trans (budgets d k),
    fun _ _ _ _ g => (atLeastSix g).1⟩

theorem conflictSize (m : Nat) :
    (∃ t ss d k, (labels ss).length≤m ∧ Gap (energy t ss) d k) ↔ 6≤m := by
  constructor
  · rintro ⟨t,ss,d,k,b,a⟩
    exact Nat.le_trans (atLeastSix a).1 b
  exact fun h => ⟨_,_,_,_,by rw [minimum.1];exact h,giveGap budgets⟩

#print axioms conflictSize
end SmallConflict
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel

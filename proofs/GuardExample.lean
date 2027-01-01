import GuardEmbed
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

def Frontier (f : Energy) := ∀ d k, Budget f d k ↔ 4≤d ∧ 12≤k ∨ 5≤d ∧ 11≤k

theorem fileConflict : ∃ t ss, ss.map Site.i⊆List.range 11 ∧
    Frontier (energy t ss) ∧
    ∀ d k, Reach (energy t ss) d k ↔ 4≤d ∧ 12≤k ∨ 5≤d ∧ 11≤k := by
  obtain ⟨t,ss,b,h⟩ := embed small
  exact ⟨t,ss,b,fun d k => (budgetLaw h).trans (conflict d k),
    fun d k => reachLaw.trans ((budgetLaw h).trans (conflict d k))⟩

theorem incompatible (h : Frontier f) :
    Budget f 4 12 ∧ Budget f 5 11 ∧ ¬Reach f 4 11 ∧
    (∀ p, Valid f p → 4≤depth p ∧ 11≤visits p) := by
  refine ⟨(h ..).mpr (by decide),(h ..).mpr (by decide),?_,?_⟩
  · rw [reachLaw,h];decide
  intro p a
  have e := (h (depth p) (visits p)).mp (reachLaw.mp ⟨p,a,Nat.le_refl _,Nat.le_refl _⟩)
  omega

#print axioms fileConflict
end Guarded
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel

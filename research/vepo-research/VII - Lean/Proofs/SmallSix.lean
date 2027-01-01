import SmallShorten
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

def Gap (f : Energy) (d k : Nat) :=
  (∃ a, Budget f d a) ∧ (∃ b, Budget f b k) ∧ ¬Budget f d k

theorem needs (s : Supported vs f) (g : Gap f d k) :
    3≤d ∧ d+2≤k ∧ k<2^d ∧ d<vs.length-2 := by
  obtain ⟨⟨_,p,h,a,_⟩,⟨_,q,u,_,b⟩,e⟩ := g
  have m : k<2^d := by
    have := Nat.le_trans (capacity p) (Nat.pow_le_pow_right (by decide) a)
    exact Nat.lt_of_not_ge (fun w => e ⟨_,h,a,Nat.le_trans this w⟩)
  have n : d+2≤k := by
    have r : d<depth q := Nat.lt_of_not_ge (fun w => e ⟨_,u,w,b⟩)
    have t : size q+1=leaves q := nodes _
    have := room q
    omega
  have z : d<vs.length-2 := by
    obtain ⟨r,y,l,c⟩ := shorten s u
    exact Nat.lt_of_not_ge (fun w => e ⟨_,y,by omega,by omega⟩)
  refine ⟨?_,n,m,z⟩
  by_cases h : d≤2
  · have : d=0 ∨ d=1 ∨ d=2 := by omega
    rcases this with rfl|rfl|rfl <;> omega
  omega

theorem atLeastSix (g : Gap (energy t ss) d k) :
    6≤(labels ss).length ∧ ((labels ss).length≤6 → d=3 ∧ 5≤k ∧ k≤7) := by
  have s : Supported (labels ss) (energy t ss) :=
    fun x y e => energySupport t ss x y (fun i m => e i (List.mem_eraseDups.mpr m))
  obtain ⟨a,b,c,u⟩ := needs s g
  refine ⟨by omega,fun h => ?_⟩
  have z : d=3 := by omega
  rw [z] at c
  omega

#print axioms atLeastSix
end SmallConflict
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel

import LeafPrune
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
namespace LeafCount
open Sharp SupportGap Triples.Rewards
variable {us : List Nat} {p q : Plan} {n k d : Nat} {g : Energy}

theorem keepOld (f : Energy) (m : i∈D) (v : Bits) :
    residual (fix i (v i) f) D v=residual f D v := by
  funext x
  unfold residual fix
  apply congrArg f
  funext j
  by_cases e : j=i <;> simp [setAt,force,e,m]

theorem keepNew (f : Energy) (m : i∉D) (v : Bits) (b : Bool) :
    residual (fix i b f) (i::D) (setAt v i b)=fix i b (residual f D v) := by
  funext x
  unfold residual fix
  apply congrArg f
  funext j
  by_cases e : j=i <;> simp [setAt,force,e,m]

theorem keep (a : Valid f p) (D : SetList) (v : Bits) :
    Valid (residual f D v) (prune p D v) := by
  induction p generalizing D v f with
  | leaf => exact closed a D v
  | ask i l r u w =>
    rw [prune]
    split
    · rename_i m
      rw [← keepOld f m v]
      cases h : v i
      · exact u a.1 D v
      exact w a.2 D v
    rename_i m
    rw [Valid,← keepNew f m,← keepNew f m]
    exact ⟨u a.1 _ _,w a.2 _ _⟩

theorem compress (a : Valid f p) :
    ∃ r, Valid f r ∧ queries r⊆queries p ∧ Fresh r ∧ leaves r=visits p := by
  obtain ⟨e,h,s⟩ := pruneLaw p [] base
  have z : residual f [] base=f := by
    funext x;rw [residual,show force [] base x=x by funext i;simp [force]]
  exact ⟨_,z ▸ keep a [] base,fun {_} m => (s _ m).1,h,e⟩

#print axioms compress
end LeafCount
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel

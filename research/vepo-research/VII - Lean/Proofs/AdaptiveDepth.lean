import AdaptivePlay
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

def Within (f : Energy) (us : List Nat) : Nat → Prop
  | 0 => Ready f
  | n+1 => Ready f ∨ ∃ i∈us,
      Within (fix i false f) us n ∧ Within (fix i true f) us n

def allowed (us : List Nat) : Plan → Prop
  | .leaf => True
  | .ask i l h => i∈us ∧ allowed us l ∧ allowed us h

theorem withinLaw (f : Energy) (us : List Nat) (n : Nat) :
    Within f us n ↔ ∃ p, allowed us p ∧ Valid f p ∧ depth p≤n := by
  induction n generalizing f with
  | zero =>
    rw [Within]
    constructor
    · exact fun h => ⟨.leaf, trivial, h, Nat.le_refl _⟩
    rintro ⟨p,_,h,d⟩
    cases p with
    | leaf => exact h
    | ask => simp [depth] at d
  | succ n ih =>
    rw [Within]
    constructor
    · rintro (a|⟨i,m,l,h⟩)
      · exact ⟨.leaf,trivial,a,Nat.zero_le _⟩
      obtain ⟨u,p,q,e⟩ := (ih _).mp l
      obtain ⟨v,r,s,d⟩ := (ih _).mp h
      exact ⟨.ask i u v,⟨m,p,r⟩,⟨q,s⟩,by rw [depth];omega⟩
    rintro ⟨p,h,g,d⟩
    cases p with
    | leaf => exact .inl g
    | ask i l r =>
      rw [depth] at d
      exact .inr ⟨i,h.1,(ih _).mpr ⟨l,h.2.1,g.1,by omega⟩,
        (ih _).mpr ⟨r,h.2.2,g.2,by omega⟩⟩

#print axioms withinLaw
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel

import RewardThird
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace PairwiseCost
open Unary Alternating
variable {vs : List Nat} {f : Energy} {i j : Nat} {x y : Bits} {ss : List Site}

variable {D : SetList} {v s : Bits}

namespace Triples
variable {k n : Nat} {us : List Nat} {g : Energy}

variable {es : Graph} {A B e : SetList}

namespace Rewards
open Adaptive
variable {ls : SetList} {c : Int}

def Good (es : Graph) (D : SetList) (v : Bits) :=
  ∀ e∈es, LitUp e D v → SupportGap.Few e D

def priceOf (c : Int) (es : Graph) : Energy := fun x => c+penalty es x

theorem addThird (f g : Energy) (i j k : Nat) (x : Bits) :
    third (fun z => f z+g z) i j k x=third f i j k x+third g i j k x := by
  simp only [third,marginal,mixed];omega

theorem nonpositive (p : i≠j) (u : k≠i) (w : k≠j)
    (l : i∉D) (r : j∉D) (s : k∉D) (es : Graph) :
    third (residual (penalty es) D v) i j k ones≤0 := by
  induction es with
  | nil => exact Int.le_refl _
  | cons e es ih =>
    change third (fun z => residual (miss e) D v z+residual (penalty es) D v z) _ _ _ _≤_
    rw [addThird]
    have := harmless (v:=v) p u w l r s e
    omega

theorem negative (a : LitUp e D v) (p : i≠j) (u : k≠i) (w : k≠j)
    (l : i∉D) (r : j∉D) (s : k∉D) (x : i∈e) (y : j∈e) (z : k∈e) (m : e∈es) :
    third (residual (penalty es) D v) i j k ones<0 := by
  induction es with
  | nil => simp at m
  | cons d es ih =>
    change third (fun z => residual (miss d) D v z+residual (penalty es) D v z) _ _ _ _<_
    rw [addThird]
    rcases List.mem_cons.mp m with rfl|m
    · rw [bright a p u w l r s x y z]
      have := nonpositive (v:=v) p u w l r s es
      omega
    have := harmless (v:=v) p u w l r s d
    have := ih m
    omega

theorem required (q : Pairwise (residual (priceOf c es) D v)) : Good es D v := by
  intro e m a
  apply Classical.byContradiction
  intro h
  obtain ⟨i,x,l⟩ := SupportGap.extra h 0
  obtain ⟨j,y,r⟩ := SupportGap.extra h i
  obtain ⟨k,z,s⟩ := SupportGap.third h i j
  simp only [List.mem_cons,not_or] at l r s
  have n := negative a (Ne.symm r.1) s.1 s.2.1 l.2 r.2 s.2.2 x y z m
  have g : third (residual (priceOf c es) D v) i j k ones=0 := by
    rw [third,marginal,Sharp.baseDiff q _ (setAt ones k false),Int.sub_self]
  change third (fun z => c+residual (penalty es) D v z) _ _ _ _=0 at g
  rw [addThird] at g
  have b : third (fun _ => c) i j k ones=0 := by simp [third,marginal,mixed]
  omega

#print axioms required
end Rewards
end Triples
end PairwiseCost
end Residual
end Alignment
end CutModel

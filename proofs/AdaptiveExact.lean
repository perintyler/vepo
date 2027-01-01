import AdaptivePaths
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

namespace SupportGap
open Sharp
variable {us : List Nat} {p : Plan} {n k : Nat} {g : Energy}

theorem fewBound (n : vs.Nodup) (h : Few vs D) : vs.length-2≤D.length := by
  obtain ⟨i,j,m⟩ := h
  have e := n.length_le_of_subset m
  simp only [List.length_cons] at e
  omega

theorem exact (s : queries p⊆vs) (a : Family vs p f) (u : Varies vs p f)
    (q : (queries p).Nodup) (z : vs.Nodup) :
    Exact f (min (depth p) (vs.length-2)) (min (size p) (vs.length-2)) := by
  have h := almost a.1
  have m := (allowedLaw _).mpr s
  have g := valid a.2
  refine ⟨⟨vs,?_,?_⟩,?_,?_⟩
  · by_cases e : depth p≤vs.length-2
    · rw [Nat.min_eq_left e]
      exact (withinLaw ..).mpr ⟨p,m,g,Nat.le_refl _⟩
    rw [Nat.min_eq_right (by omega)]
    exact fixedWithin h
  · by_cases e : size p≤vs.length-2
    · rw [Nat.min_eq_left e]
      exact ⟨_,s,q,Nat.le_refl _,exhaustion g ((allowedLaw _).mpr (List.Subset.refl _))⟩
    rw [Nat.min_eq_right (by omega)]
    exact h
  · intro w n r
    obtain ⟨x,y,e⟩ := longPath q
    obtain ⟨p',b,c,d⟩ := (withinLaw ..).mp r
    obtain ⟨_,j,l⟩ := routeLaw c b x
    rcases (residualLaw s a u).mp l with t|t
    · have := fewBound z t;omega
    have := y.length_le_of_subset t
    omega
  intro D b
  rcases (fixedLaw s a u q).mp b with t|t
  · have := fewBound z t;omega
  exact Nat.le_trans (Nat.min_le_left _ _) (q.length_le_of_subset t)

def index : Plan → Nat → Plan
  | .leaf, _ => .leaf
  | .ask _ l r, i => .ask i (index l (i+1)) (index r (i+1+size l))

theorem indexed (p : Plan) (i : Nat) :
    depth (index p i)=depth p ∧ queries (index p i)=List.range' i (size p) := by
  induction p generalizing i with
  | leaf => exact ⟨rfl,rfl⟩
  | ask j l r a b =>
    rw [index,depth,depth,(a _).1,(b _).1,queries,(a _).2,(b _).2,
      List.range'_append_1,fork,List.range'_succ]
    exact ⟨rfl,rfl⟩

#print axioms exact
end SupportGap
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel

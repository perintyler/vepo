import LeafClip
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

theorem clipValid (s : queries p⊆vs) (a : Fresh p) (u : Family vs p f) :
    Valid f (clip (vs.length-2) p) := by
  obtain ⟨b,m,_,h⟩ := clipped a (vs.length-2)
  apply validRoutes b
  intro x
  by_cases e : (route x p).length≤vs.length-2
  · rw [h,List.take_of_length_le e]
    exact (routeLaw (valid u.2) ((allowedLaw _).mpr s) x).2.2
  have z := fewFull (((withinQueries _ x).trans m).trans s) (routeFresh b x)
    (by rw [h,List.length_take];omega)
  exact fewWorks u.1 z x

theorem dominates (s : queries p⊆vs) (a : Fresh p) (u : Family vs p f) (w : Varies vs p f)
    (z : vs.Nodup) (b : Valid f q) (x : Bits) :
    card (route x (clip (vs.length-2) p))≤card (route x q) := by
  obtain ⟨h,_,_,t⟩ := clipped a (vs.length-2)
  rw [cardEq (routeFresh h x),t,List.length_take]
  have m := (routeLaw b ((allowedLaw _).mpr (List.Subset.refl _)) x).2.2
  rcases (residualLaw s u w).mp m with r|r
  · have e : Few vs (route x q).eraseDups := by
      obtain ⟨i,j,d⟩ := r
      refine ⟨i,j,fun k l => ?_⟩
      simpa using d l
    exact Nat.le_trans (Nat.min_le_left ..) (fewBound z e)
  exact Nat.le_trans (Nat.min_le_right ..) ((routeFresh a x).length_le_of_subset
    fun _ m => List.mem_eraseDups.mpr (r m))

theorem smallest (s : queries p⊆vs) (a : Fresh p) (u : Family vs p f) (w : Varies vs p f)
    (z : vs.Nodup) (b : Valid f q) :
    leaves (clip (vs.length-2) p)≤visits q := by
  rw [← freshVisits (clipped a _).1]
  exact compare (dominates s a u w z b)

#print axioms smallest
end LeafCount
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel

import AdaptiveDemands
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

def Few (vs D : List Nat) := ∃ i j, vs⊆i::j::D

theorem fewWorks (a : Supported vs f) (q : Few vs D) : All f D := by
  obtain ⟨i,j,h⟩ := q
  intro v
  apply two (i:=i) (j:=j)
  intro x y m
  refine a _ _ (fun k e => ?_)
  by_cases p : k∈D
  · simp [force,p]
  have b := h e
  simp only [List.mem_cons,p,or_false] at b
  simp [force,p,m k (by simpa using b)]

theorem extra (q : ¬Few vs D) (i : Nat) : ∃ j∈vs, j∉i::D := by
  apply Classical.byContradiction
  intro h
  exact q ⟨i,i,fun k e => List.mem_cons_of_mem _ (Classical.byContradiction
    (fun n => h ⟨k,e,n⟩))⟩

theorem third (q : ¬Few vs D) (i j : Nat) : ∃ k∈vs, k∉i::j::D := by
  apply Classical.byContradiction
  intro h
  exact q ⟨i,j,fun k e => Classical.byContradiction (fun n => h ⟨k,e,n⟩)⟩

theorem tightRoute (s : queries p⊆vs) (a : Family vs p f) (u : Varies vs p f)
    (h : Pairwise (residual f D v)) (q : ¬Few vs D) : route v p⊆D := by
  obtain ⟨x,m,e⟩ := coversPins vs v
  rw [sameResidual a.1 e] at h
  rw [sameRoute s e]
  intro i n
  apply Classical.byContradiction
  intro b
  obtain ⟨j,w,l⟩ := extra q i
  obtain ⟨k,r,z⟩ := third q i j
  simp only [List.mem_cons,not_or] at l z
  exact u x m i n j w k r (Ne.symm l.1) (Ne.symm z.1) (Ne.symm z.2.1)
    (specializeTest h b l.2 z.2.2)

theorem residualLaw (s : queries p⊆vs) (a : Family vs p f) (u : Varies vs p f) :
    Ready (residual f D v) ↔ Few vs D ∨ route v p⊆D := by
  constructor
  · intro h
    by_cases q : Few vs D
    · exact .inl q
    exact .inr (tightRoute s a u h.1 q)
  rintro (m|m)
  · exact fewWorks a.1 m v
  exact enlarge m (routeLaw (valid a.2) ((allowedLaw _).mpr s) v).2.2

#print axioms residualLaw
end SupportGap
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel

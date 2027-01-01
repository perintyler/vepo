import LeafPrescribe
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

def Joint (f : Energy) (d n k : Nat) :=
  Exact f d n ∧ (∃ p, Valid f p ∧ leaves p=k) ∧ ∀ q, Valid f q → k≤visits q

theorem bounds (h : Joint f d n k) : d≤n ∧ n<k ∧ k≤2^d := by
  obtain ⟨e,⟨p,a,rfl⟩,m⟩ := h
  obtain ⟨D,_,_,b,y⟩ := unionBound a ((allowedLaw _).mpr (List.Subset.refl _))
  have := nodes p
  have := e.2.2 D y
  obtain ⟨us,b,_⟩ := e.1
  obtain ⟨q,_,v,w⟩ := (withinLaw ..).mp b
  exact ⟨(limits e).1,by omega,Nat.le_trans (m q v) (Nat.le_trans (atMost ..)
    (Nat.le_trans (capacity q) (Nat.pow_le_pow_right (by decide) w)))⟩

theorem jointLaw (s : queries p⊆vs) (a : Fresh p) (u : Family vs p f) (w : Varies vs p f)
    (z : vs.Nodup) :
    Joint f (min (depth p) (vs.length-2)) (min (card (queries p)) (vs.length-2))
      (leaves (clip (vs.length-2) p)) := by
  have h := clipValid s a u
  obtain ⟨b,m,e,_⟩ := clipped a (vs.length-2)
  refine ⟨⟨⟨vs,?_,?_⟩,?_,fun _ t => fixedSize s a u w z t⟩,⟨_,h,rfl⟩,
    fun _ t => smallest s a u w z t⟩
  · exact (withinLaw ..).mpr ⟨_,(allowedLaw _).mpr (m.trans s),h,by omega⟩
  · by_cases c : card (queries p)≤vs.length-2
    · rw [Nat.min_eq_left c]
      refine ⟨_,fun _ r => s (List.mem_eraseDups.mp r),distinct _,Nat.le_refl _,?_⟩
      exact exhaustion (valid u.2) ((allowedLaw _).mpr fun _ r => List.mem_eraseDups.mpr r)
    rw [Nat.min_eq_right (by omega)]
    exact almost u.1
  intro us n g
  obtain ⟨x,y,r⟩ := deepRoute a
  obtain ⟨q,v,j,l⟩ := (withinLaw ..).mp g
  have t := dominates s a u w z j x
  rw [cardEq (routeFresh b _),(clipped a _).2.2.2,List.length_take,r] at t
  have c : card (route x q)≤(route x q).length :=
    (distinct _).length_le_of_subset (fun _ m => List.mem_eraseDups.mp m)
  have := (routeLaw j v x).2.1
  omega

#print axioms jointLaw
end LeafCount
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel

import LeafPaint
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

theorem prescribe (a : d≤n) (b : n<k) (c : k≤2^d) :
    ∃ p, Fresh p ∧ depth p=d ∧ leaves p=k ∧ ∀ j, j∈queries p ↔ j<n := by
  obtain ⟨p,h,u⟩ := shape d (k-1) (by omega) (by omega)
  obtain ⟨m,e⟩ := painted (p:=p) (n:=n) (by omega) (by omega) 0
  obtain ⟨w,g⟩ := shapeLaw p 0 n
  have z : size p+1=leaves p := nodes p
  exact ⟨_,m,w.trans h,by omega,by simpa using e⟩

theorem cardLaw (a : ∀ j, j∈queries p ↔ j<n) : card (queries p)=n := by
  have u : queries p⊆List.range n := fun j m => List.mem_range.mpr ((a j).mp m)
  have b : List.range n⊆queries p := fun j m => (a j).mpr (List.mem_range.mp m)
  have c := cardMono u
  have e := cardMono b
  rw [cardEq List.nodup_range,List.length_range] at c e
  omega

theorem fixedSize (s : queries p⊆vs) (a : Fresh p) (u : Family vs p f) (w : Varies vs p f)
    (z : vs.Nodup) (b : All f D) : min (card (queries p)) (vs.length-2)≤D.length := by
  rcases (fixedRule s u w a).mp b with h|h
  · exact Nat.le_trans (Nat.min_le_right ..) (fewBound z h)
  exact Nat.le_trans (Nat.min_le_left ..)
    ((distinct _).length_le_of_subset (fun _ m => h (List.mem_eraseDups.mp m)))

#print axioms prescribe
end LeafCount
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel

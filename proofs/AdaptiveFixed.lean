import AdaptiveRoute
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

variable {us : List Nat} {p : Plan} {n : Nat}

def Fixed (f : Energy) (us : List Nat) (n : Nat) :=
  ∃ D, D⊆us ∧ D.Nodup ∧ D.length≤n ∧ All f D

theorem clean (m : D⊆us) (a : All f D) (b : D.length≤n) :
    Fixed f us n := by
  refine ⟨D.eraseDups,fun _ h => m (List.mem_eraseDups.mp h),distinct _,
    Nat.le_trans ((distinct D).length_le_of_subset (fun _ h => List.mem_eraseDups.mp h)) b,fun v => enlarge ?_ (a v)⟩
  exact fun _ h => List.mem_eraseDups.mpr h

theorem fixedWithin (h : Fixed f us n) : Within f us n := by
  obtain ⟨D,m,_,z,a⟩ := h
  obtain ⟨p,e,b,g⟩ := (withinLaw ..).mp (fixedTree a (fun _ h => m h))
  exact (withinLaw ..).mpr ⟨p,e,b,Nat.le_trans g z⟩

theorem invariant (a : Pairwise f) (h : Ready (residual f D v)) : All f D := by
  obtain ⟨fs,rfl⟩ := a
  intro w
  exact ⟨⟨_,restrictLaw ..⟩,(pinLaw ..).mpr ((pinLaw ..).mp h.2)⟩

theorem quadratic (a : Pairwise f) : Within f us n ↔ Fixed f us n := by
  refine ⟨fun h => ?_,fixedWithin⟩
  obtain ⟨p,m,e,z⟩ := (withinLaw ..).mp h
  obtain ⟨q,b,t⟩ := routeLaw e m base
  exact clean q (invariant a t) (Nat.le_trans b z)

#print axioms quadratic
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel

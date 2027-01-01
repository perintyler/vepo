import SmallTable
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

theorem flipPairs (a : Pairwise f) (v : Bits) : Pairwise (recode f v) := by
  obtain ⟨fs,rfl⟩ := a
  induction fs with
  | nil => exact ⟨[],rfl⟩
  | cons e es ih =>
    obtain ⟨bs,h⟩ := ih
    exact ⟨⟨e.i,e.j,fun x y => e.tab (v e.i ^^ x) (v e.j ^^ y)⟩::bs,by
      funext x
      rw [price,h]
      rfl⟩

theorem readyIff (s : Supported vs f) :
    Ready f ↔ Static vs f ∧ ∃ v, Colors (required vs f) v := by
  refine ⟨fun h => ⟨(representation s).mp h.1,(balance _).mpr (obstruction s h.2)⟩,?_⟩
  rintro ⟨a,v,u⟩
  have h := (representation s).mpr a
  obtain ⟨fs,e⟩ := flipPairs h v
  have m : Submod (price fs) := by rw [e];exact (colorsLaw s v).mpr u
  refine ⟨h,v,?_⟩
  rw [← e,CutModel.criterion]
  rw [← funext (grouped fs)] at m
  intro p t d
  have l := sorted fs p t
  have z := isolate p (by omega) (keys fs) (group fs) (CutModel.distinct _) (sorted fs)
  rw [ite_eq_left t] at z
  have := m (pulse p.1) (pulse p.2)
  simp only [diff] at z
  omega

def verify (vs : List Nat) (f : Energy) (v : Bits) :=
  vs.all fun i => vs.all fun j =>
    let d := mixed f i j base
    (d==0 || ((v i ^^ v j) == decide (0<d))) &&
    (worlds vs).all fun x => mixed f i j x == d

theorem verified (s : Supported vs f) (h : verify vs f v=true) : Ready f := by
  simp only [verify,List.all_eq_true,Bool.and_eq_true,Bool.or_eq_true,beq_iff_eq] at h
  have u : Static vs f := by
    intro i m j n x
    obtain ⟨y,e,b⟩ := coversPins vs x
    rw [Triples.stableMixed s i j x y b]
    exact (h i m j n).2 _ e
  refine (readyIff s).mpr ⟨u,v,?_⟩
  rintro i j b ⟨m,n,x,d,rfl⟩
  rw [u i m j n x] at d ⊢
  exact (h i m j n).1.resolve_left d

#print axioms verified
end SmallConflict
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel

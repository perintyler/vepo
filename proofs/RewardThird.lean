import RewardPair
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

def ones : Bits := fun _ => true

theorem dark (a : ¬LitUp e D v) :
    residual (miss e) D v=(fun _ => 2) := by
  funext x
  rw [residual,miss]
  split
  · rename_i h
    exact (a (fun i m b => by simpa [force,b] using List.all_eq_true.mp h i m)).elim
  rfl

theorem bright (a : LitUp e D v) (p : i≠j) (u : k≠i) (w : k≠j)
    (l : i∉D) (r : j∉D) (s : k∉D) (x : i∈e) (y : j∈e) (z : k∈e) :
    third (residual (miss e) D v) i j k ones= -2 := by
  rw [third,marginal,intact l r,intact l r,inside x y p,inside x y p,
    unlit (x:=corner i j true true (force D v (setAt ones k false))) z (by
      simp [corner,setAt,force,s,u,w])]
  have h : e.all (corner i j true true (force D v (setAt ones k true)))=true := by
    apply List.all_eq_true.mpr
    intro m b
    by_cases d : m∈D
    · simp [corner,force,d,a m b d]
    simp [corner,force,d,setAt,ones]
  rw [miss,ite_eq_left h]
  decide

theorem harmless (p : i≠j) (u : k≠i) (w : k≠j)
    (l : i∉D) (r : j∉D) (s : k∉D) (e : SetList) :
    third (residual (miss e) D v) i j k ones≤0 := by
  by_cases a : LitUp e D v
  · by_cases x : i∈e
    · by_cases y : j∈e
      · by_cases z : k∈e
        · rw [bright a p u w l r s x y z];decide
        have h : miss e (corner i j true true (force D v (setAt ones k true)))=
            miss e (corner i j true true (force D v (setAt ones k false))) :=
          agree (fun m b => by simp [corner,force,setAt,show m≠k by rintro rfl;contradiction])
        rw [third,marginal,intact l r,intact l r,inside x y p,inside x y p,h]
        omega
      rw [third,marginal,intact l r,intact l r,outsideRight y,outsideRight y];decide
    rw [third,marginal,intact l r,intact l r,outsideLeft x,outsideLeft x];decide
  rw [dark a];exact Int.le_refl _

#print axioms bright
#print axioms harmless
end Rewards
end Triples
end PairwiseCost
end Residual
end Alignment
end CutModel

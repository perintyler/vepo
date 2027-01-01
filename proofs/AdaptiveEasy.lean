import AdaptiveUnion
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

namespace Sharp
variable {g : Energy} {k j' : Nat} {p : Plan} {c : Int}

def Easy (f : Energy) := Pairwise f ∧ Submod f

theorem ready (a : Easy f) : Ready f := by
  obtain ⟨⟨fs,rfl⟩,u⟩ := a
  refine ⟨⟨fs,rfl⟩,base,?_⟩
  have w : recode (price fs) base=price fs := by
    funext x
    have h : flipBits base x=x := by funext i;simp [base,flipBits]
    rw [recode,h]
  rw [w,CutModel.criterion]
  rw [← funext (grouped fs)] at u
  intro p m d
  have v := sorted fs p m
  have z := isolate p (by omega) (keys fs) (group fs) (CutModel.distinct _) (sorted fs)
  rw [ite_eq_left m] at z
  have := u (pulse p.1) (pulse p.2)
  simp only [diff] at z
  omega

theorem plus (a : Easy f) (b : Easy g) : Easy (fun x => f x+g x) := by
  obtain ⟨⟨fs,rfl⟩,u⟩ := a
  obtain ⟨⟨gs,rfl⟩,v⟩ := b
  exact ⟨⟨_,funext (added fs gs)⟩,fun x y => by dsimp only;have := u x y;have := v x y;omega⟩

theorem constant (c : Int) : Easy (fun _ => c) :=
  ⟨⟨[⟨0,0,fun _ _ => c⟩],by funext x;simp [price]⟩,fun x y => Int.le_refl _⟩

theorem pin (a : Easy f) (i : Nat) (b : Bool) : Easy (fix i b f) := by
  obtain ⟨⟨fs,rfl⟩,q⟩ := a
  constructor
  · refine ⟨_,(restrictLaw fs [i] (fun _ => b)).trans ?_⟩
    funext x
    unfold residual fix
    apply congrArg (price fs)
    funext k;simp [force,setAt]
  intro x y
  have u := q (setAt x i b) (setAt y i b)
  have l : lo (setAt x i b) (setAt y i b)=setAt (lo x y) i b := by
    funext k;by_cases h : k=i <;> simp [lo,setAt,h]
  have r : hi (setAt x i b) (setAt y i b)=setAt (hi x y) i b := by
    funext k;by_cases h : k=i <;> simp [hi,setAt,h]
  rw [l,r] at u
  exact u

def surcharge (i j : Nat) (b : Bool) : Energy :=
  fun x => if b && x i && !x j then 2 else 0

theorem negativePair (i j : Nat) (b : Bool) : Easy (surcharge i j b) := by
  refine ⟨⟨[⟨i,j,fun l r => if b && l && !r then 2 else 0⟩],
    by funext x;simp [price,surcharge]⟩,?_⟩
  intro x y
  unfold surcharge lo hi
  cases b <;> cases x i <;> cases x j <;> cases y i <;> cases y j <;> decide

#print axioms ready
end Sharp
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel

import GuardConflict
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
namespace Guarded
open Sharp SupportGap Triples.Rewards LeafCount
variable {us : List Nat} {p q : Plan} {n k d : Nat} {g : Energy}

abbrev Edge := Nat × Nat

def toll : List Edge → Energy
  | [] => fun _ => 0
  | (i,j)::es => fun x => pairAt ones i j x + toll es x

def edges (gs : List Nat) := gs.flatMap fun i => gs.map fun j => (i,j)

theorem edgeLaw {gs : List Nat} : (i,j)∈edges gs ↔ i∈gs ∧ j∈gs := by
  simp [edges]

theorem easyToll (es : List Edge) : Easy (toll es) := by
  induction es with
  | nil => exact constant _
  | cons e es ih => exact plus (dotEasy ..) ih

theorem singleFee (a : i≠j) (u w : Nat) (x : Bits) :
    mixed (pairAt ones u w) i j x≤0 ∧
    ((i,j)=(u,w) → mixed (pairAt ones u w) i j x<0) := by
  constructor
  · by_cases b : u=i <;> by_cases c : u=j <;> by_cases e : w=i <;> by_cases g : w=j <;>
      simp [mixed,pairAt,dot,ones,corner,b,c,e,g] <;> grind
  intro z
  cases z
  simp [mixed,pairAt,dot,ones,corner,Ne.symm a]

theorem fee (a : i≠j) (es : List Edge) (x : Bits) :
    mixed (toll es) i j x≤0 ∧ ((i,j)∈es → mixed (toll es) i j x<0) := by
  induction es with
  | nil => simp [toll,mixed]
  | cons e es ih =>
    obtain ⟨u,w⟩ := e
    have h := singleFee a u w x
    simp only [mixed,toll,List.mem_cons] at h ih ⊢
    grind

theorem easyTimes (a : Easy f) (c : Int) (b : 0≤c) : Easy (fun x => c*f x) := by
  obtain ⟨n,rfl⟩ := Int.eq_ofNat_of_zero_le b
  induction n with
  | zero => simpa using (constant 0)
  | succ n ih =>
    simpa [Int.add_mul] using (Sharp.plus (ih (by omega)) a)

#print axioms fee
end Guarded
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel

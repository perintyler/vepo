import LeafSpectrum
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

def Flat (f : Energy) := ∀ x y, f x=f y

def Computes (f : Energy) : Plan → Prop
  | .leaf => Flat f
  | .ask i l r => Computes (fix i false f) l ∧ Computes (fix i true f) r

def Possible (f : Energy) (d k : Nat) :=
  ∃ p, Computes f p ∧ depth p≤d ∧ leaves p≤k

def column (i : Nat) : Nat :=
  match i with
  | 0 => 2863311530
  | 1 => 3435973836
  | 2 => 4042322160
  | 3 => 4278255360
  | 4 => 4294901760
  | _ => 0

def rows (m i : Nat) (b : Bool) :=
  m &&& (if b then column i else 4294967295 ^^^ column i)

def single (t m : Nat) := (t &&& m == 0) || (t &&& m == m)

def score (t : Nat) : Nat → Nat → Nat
  | 0, m => if single t m then 1 else 33
  | d+1, m =>
    if single t m then 1 else
    let branch := fun i => score t d (rows m i false)+score t d (rows m i true)
    min (branch 0) (min (branch 1) (min (branch 2) (min (branch 3) (branch 4))))

def truth : Nat := 2010131199

theorem depthFour : score truth 4 4294967295=12 := by decide +kernel

theorem depthFive : score truth 5 4294967295=11 := by decide +kernel

#print axioms depthFive
end Guarded
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel

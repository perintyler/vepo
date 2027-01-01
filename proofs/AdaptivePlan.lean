import PairwiseBranches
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

inductive Plan where
  | leaf
  | ask (i : Nat) (low high : Plan)
deriving Repr, DecidableEq

def depth : Plan → Nat
  | .leaf => 0
  | .ask _ l h => max (depth l) (depth h)+1

def fix (i : Nat) (b : Bool) (f : Energy) : Energy := fun x => f (setAt x i b)

def Valid (f : Energy) : Plan → Prop
  | .leaf => Ready f
  | .ask i l h => Valid (fix i false f) l ∧ Valid (fix i true f) h

def branchAt (ss : List Site) (i : Nat) (b : Bool) :=
  frozen ss [i] (fun _ => b)

theorem branchLaw (t : Word) (ss : List Site) (i : Nat) (b : Bool) :
    energy t (branchAt ss i b)=fix i b (energy t ss) := by
  rw [branchAt,energyLaw]
  funext x
  rw [fix,residual]
  apply congrArg (energy t ss)
  funext k
  simp [force,setAt]

def evaluate (t : Word) (ss : List Site) : Plan → Bool
  | .leaf => (network t ss).isSome
  | .ask i l h =>
    evaluate t (branchAt ss i false) l && evaluate t (branchAt ss i true) h

theorem evaluateLaw (p : Plan) : evaluate t ss p=true ↔ Valid (energy t ss) p := by
  induction p generalizing ss with
  | leaf => rw [evaluate,switchTest,Valid,Ready]
  | ask i l h u w => rw [evaluate,Bool.and_eq_true,u,w,branchLaw,branchLaw,Valid]

#print axioms evaluateLaw
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel

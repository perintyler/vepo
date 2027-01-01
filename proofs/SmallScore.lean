import SmallProbe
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

def terminal (f : Energy) : List Nat → Bool
  | [i,j,k] => probe f i j k
  | _ => true

def kids (s : List Nat) (f : Energy) (step : List Nat → Energy → Nat) :=
  s.map fun i => step (s.filter (· != i)) (fix i false f)+
    step (s.filter (· != i)) (fix i true f)

def combine (ns : List Nat) :=
  if ns.all (· == 2) then 1 else ns.foldr min 33

def test : Nat → List Nat → Energy → Nat
  | 0, s, f => if terminal f s then 1 else 33
  | d+1, s, f => combine (kids s f (test d))

theorem terminalLaw (s : Supported vs f) (h : Ready f) : terminal f vs=true := by
  match vs with
  | [i,j,k] => exact necessaryProbe s h (by simp) (by simp) (by simp)
  | [] | [_] | [_,_] | _::_::_::_::_ => rfl

theorem trivialScore (s : Supported vs f) (h : Ready f) (d : Nat) :
    test d vs f=1 := by
  induction d generalizing f vs with
  | zero => simp [test,terminalLaw s h]
  | succ d ih =>
    have w (i : Nat) (b : Bool) : Ready (fix i b f) := by
      have z := closed h [i] (fun _ => b)
      have e : residual f [i] (fun _ => b)=fix i b f := by
        funext x
        unfold residual fix
        apply congrArg f
        funext j;simp [force,setAt]
      rwa [e] at z
    have a (i : Nat) (b : Bool) := ih (fewer s i b) (w i b)
    simp [test,combine,kids,List.all_map,Function.comp_def,a]

#print axioms trivialScore
end SmallConflict
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel

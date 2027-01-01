import TripleRapid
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

def miss (e : SetList) : Energy := fun x => if e.all x then 0 else 2

def penalty : Graph → Energy
  | [] => fun _ => 0
  | e::es => fun x => miss e x+penalty es x

def recipe : SetList → Formula
  | [] => []
  | i::e => [(i,true)] :: Alternating.gate (i,false) (recipe e)

def layout : Graph → Formula
  | [] => []
  | e::es => recipe e ++ layout es

theorem recipeLaw (e : SetList) (x : Bits) :
    2*(loss x (recipe e) : Int)=miss e x := by
  induction e with
  | nil => rfl
  | cons i e ih =>
    rw [recipe,show ∀ cs : Formula, [(i,true)] :: cs=[[(i,true)]]++cs from fun _ => rfl,
      lossAdd,gateLaw]
    have u : loss x [[(i,true)]]=(if x i then 0 else 1) := by
      cases h : x i <;> simp [loss,Alternating.count,sat,h]
    rw [u,miss,List.all_cons]
    cases h : x i <;> simp [miss] at ih ⊢ <;> omega

theorem layoutLaw (es : Graph) (x : Bits) :
    2*(loss x (layout es) : Int)=penalty es x := by
  induction es with
  | nil => rfl
  | cons e es ih =>
    have q := recipeLaw e x
    rw [layout,lossAdd,penalty]
    dsimp only
    omega

def goal (es : Graph) := target (layout es).length
def sites (es : Graph) := file (layout es) []

theorem transfer (es : Graph) :
    energy (goal es) (sites es)=(fun x => bias (layout es)+penalty es x) := by
  funext x
  rw [sites,goal,charge,show Alternating.count x []=0 by rfl,layoutLaw]
  simp

#print axioms transfer
end Rewards
end Triples
end PairwiseCost
end Residual
end Alignment
end CutModel

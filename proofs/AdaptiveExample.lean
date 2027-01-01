import AdaptiveCardinality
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

namespace SupportGap
open Sharp
variable {us : List Nat} {p : Plan} {n k : Nat} {g : Energy}

namespace Five

def cs : Formula :=
  [[(0,true),(1,false),(3,false),(4,true)],
   [(0,false),(2,false),(1,false),(3,true)],
   [(0,false),(2,false),(1,false),(4,true)],
   [(0,false),(2,false),(3,false),(4,true)]]

def low (b : Bool) := surcharge 3 4 b
def high (b : Bool) : Energy :=
  fun x => (surcharge 1 3 b x+surcharge 1 4 b x)+surcharge 3 4 b x
def amount : Energy := fun x =>
  if x 0 then high (x 2) x else low (x 1) x
def plan : Plan := .ask 0 (.ask 1 .leaf .leaf) (.ask 2 .leaf .leaf)

theorem amountLaw (x : Bits) :
    energy (target cs.length) (file cs []) x=12+amount x := by
  rw [charge]
  simp only [amount,high,low,surcharge,loss,count,sat,cs,List.map_cons,List.map_nil,
    List.sum_cons,List.sum_nil]
  cases x 0 <;> cases x 1 <;> cases x 2 <;> cases x 3 <;> cases x 4 <;> rfl

theorem legal : Strong amount plan := by
  have a (b : Bool) : fix 1 b (fix 0 false amount)=low b := by
    funext x;simp [fix,amount,low,surcharge,setAt]
  have c (b : Bool) : fix 2 b (fix 0 true amount)=high b := by
    funext x;simp [fix,amount,high,surcharge,setAt]
  have d (b : Bool) : Easy (high b) :=
    plus (plus (negativePair ..) (negativePair ..)) (negativePair ..)
  simp only [plan,Strong,a,c]
  exact ⟨⟨negativePair ..,negativePair ..⟩,d _,d _⟩

theorem run : Valid (energy (target cs.length) (file cs [])) plan := by
  rw [funext amountLaw]
  exact valid (strongAdd (easyStrong (constant _) _) legal)

#print axioms run
end Five
end SupportGap
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel

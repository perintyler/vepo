import RewardFile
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

theorem gateLength (l : Lit) (cs : Formula) :
    (Alternating.gate l cs).flatten.length=cs.flatten.length+cs.length := by
  induction cs with
  | nil => rfl
  | cons c cs ih =>
    simp only [Alternating.gate,List.map_cons,List.flatten_cons,List.length_append,
      List.length_cons] at ih ⊢
    omega

theorem recipeLength (e : SetList) :
    (recipe e).length=e.length ∧ 2*(recipe e).flatten.length=e.length*(e.length+1) := by
  induction e with
  | nil => exact ⟨rfl,rfl⟩
  | cons i e ih =>
    rw [recipe,List.flatten_cons,List.length_append,gateLength,List.length_cons,
      Alternating.gate,List.length_map,ih.1,List.length_cons,Nat.succ_mul e.length (e.length+1+1),
      Nat.mul_succ e.length (e.length+1),
      show [(i,true)].length=1 by rfl]
    omega

def volume (es : Graph) := (es.map (fun e => e.length*(e.length+1))).sum

theorem dimensions (es : Graph) :
    (layout es).length=es.flatten.length ∧ 2*(layout es).flatten.length=volume es := by
  induction es with
  | nil => exact ⟨rfl,rfl⟩
  | cons e es ih =>
    have h := recipeLength e
    simp only [layout,List.flatten_cons,List.length_append,List.flatten_append,
      volume,List.map_cons,List.sum_cons] at ih ⊢
    omega

theorem sizes (es : Graph) (x : Bits) :
    (goal es).length=2*es.flatten.length ∧
    2*(render (sites es) x).length=volume es+2*es.flatten.length := by
  rw [goal,sites,targetLength,Alternating.fixed,show Alternating.count x []=0 by rfl]
  have m := dimensions es
  omega

#print axioms sizes
end Rewards
end Triples
end PairwiseCost
end Residual
end Alignment
end CutModel

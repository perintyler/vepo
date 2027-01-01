import AdaptiveSpectrum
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

def triple (k : Nat) : Clause := [(3*k,false),(3*k+1,false),(3*k+2,true)]

def script : Plan → Nat → Formula
  | .leaf, _ => []
  | .ask _ l r, k => triple k ::
      (Alternating.gate (3*k,true) (script l (k+1)) ++ Alternating.gate (3*k,false) (script r (k+1+size l)))

theorem countScript (p : Plan) (k : Nat) : (script p k).length=size p := by
  induction p generalizing k with
  | leaf => rfl
  | ask i l r a b =>
    simp only [script,Alternating.gate,List.length_cons,List.length_append,List.length_map,a,b,fork]

theorem tripleLaw (k : Nat) (x : Bits) :
    2*(loss x [triple k] : Int)=fee k (x (3*k)) x := by
  simp only [fee,surcharge,loss,count,sat,triple,List.map_cons,List.sum_cons,List.map_nil,List.sum_nil]
  cases x (3*k) <;> cases x (3*k+1) <;> cases x (3*k+2) <;> rfl

theorem scriptLaw (p : Plan) (k : Nat) (x : Bits) :
    2*(loss x (script p k) : Int)=bill p k x := by
  induction p generalizing k with
  | leaf => rfl
  | ask i l r a b =>
    specialize a (k+1)
    specialize b (k+1+size l)
    have t := tripleLaw k x
    rw [script,show ∀ cs : Formula, triple k :: cs=[triple k]++cs from fun _ => rfl,
      lossAdd,lossAdd,gateLaw,gateLaw]
    simp only [bill,fee] at t ⊢
    cases e : x (3*k) <;> simp [e] at t ⊢ <;> omega

theorem compact (p : Plan) (k : Nat) :
    let cs := script p k
    Exact (energy (target cs.length) (file cs [])) (depth p) (size p) := by
  let cs := script p k
  have h : energy (target cs.length) (file cs [])=(fun x => bias cs+bill p k x) := by
    funext x
    rw [charge,show count x []=0 by rfl,scriptLaw]
    simp
  change Exact (energy (target cs.length) (file cs [])) _ _
  rw [h]
  exact exactBill p k (constant _)

#print axioms compact
end Sharp
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel

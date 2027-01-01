import LeafMass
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
namespace LeafCount
open Sharp SupportGap Triples.Rewards
variable {us : List Nat} {p q : Plan} {n k d : Nat} {g : Energy}

def prune : Plan → SetList → Bits → Plan
  | .leaf, _, _ => .leaf
  | .ask i l r, D, v =>
    if i∈D then (if v i then prune r D v else prune l D v)
    else .ask i (prune l (i::D) (setAt v i false)) (prune r (i::D) (setAt v i true))

theorem pruneLaw (p : Plan) (D : SetList) (v : Bits) :
    leaves (prune p D v)=reachableLeaves p D v ∧
    Fresh (prune p D v) ∧ ∀ i∈queries (prune p D v), i∈queries p ∧ i∉D := by
  induction p generalizing D v with
  | leaf => simp [prune,leaves,Fresh,reachableLeaves,queries]
  | ask i l r a b =>
    rw [prune,reachableLeaves]
    split
    · split
      · obtain ⟨e,f,g⟩ := b D v
        exact ⟨e,f,fun j m => ⟨by simp [queries,(g j m).1],(g j m).2⟩⟩
      obtain ⟨e,f,g⟩ := a D v
      exact ⟨e,f,fun j m => ⟨by simp [queries,(g j m).1],(g j m).2⟩⟩
    obtain ⟨u,w,c⟩ := a (i::D) (setAt v i false)
    obtain ⟨t,z,d⟩ := b (i::D) (setAt v i true)
    rw [leaves,u,t,Fresh,queries,queries]
    simp only [List.mem_cons,List.mem_append] at c d ⊢
    grind

theorem freshLeaves (a : Fresh p) (h : ∀ j∈queries p, j∉D) (v : Bits) :
    reachableLeaves p D v=leaves p := by
  induction p generalizing D v with
  | leaf => rfl
  | ask i l r u w =>
    rw [queries] at h
    rw [reachableLeaves,ite_eq_right (h _ List.mem_cons_self),leaves]
    obtain ⟨b,c,e,g⟩ := parts a
    rw [u e,w g] <;> simp only [List.mem_cons,List.mem_append] at * <;> grind

theorem freshVisits (a : Fresh p) : visits p=leaves p :=
  freshLeaves a (by simp) base

#print axioms pruneLaw
end LeafCount
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel

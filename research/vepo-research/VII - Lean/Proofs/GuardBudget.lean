import GuardSim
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

def Budget (g : Energy) (d k : Nat) := ∃ p, Valid g p ∧ depth p≤d ∧ leaves p≤k
def Reach (g : Energy) (d k : Nat) := ∃ p, Valid g p ∧ depth p≤d ∧ visits p≤k

theorem pruneDepth (p : Plan) (D : SetList) (v : Bits) :
    depth (prune p D v)≤depth p := by
  induction p generalizing D v with
  | leaf => exact Nat.le_refl _
  | ask i l r u w =>
    rw [prune,depth]
    split
    · split <;> have := u D v <;> have := w D v <;> omega
    rw [depth]
    have := u (i::D) (setAt v i false)
    have := w (i::D) (setAt v i true)
    omega

theorem blank (f : Energy) : residual f [] base=f := by
  funext x
  rw [residual,show force [] base x=x by funext i;simp [force]]

theorem reachLaw : Reach g d k ↔ Budget g d k := by
  constructor
  · rintro ⟨p,h,u,w⟩
    have a := LeafCount.keep h [] base
    rw [blank] at a
    exact ⟨_,a,Nat.le_trans (pruneDepth ..) u,by rw [(pruneLaw ..).1];exact w⟩
  rintro ⟨p,h,u,w⟩
  exact ⟨_,h,u,Nat.le_trans (atMost ..) w⟩

theorem budgetLaw (h : Guards vs f g) : Budget g d k ↔ Possible f d k := by
  constructor
  · rintro ⟨p,a,u,w⟩
    have z := simulate (p:=p) h (D:=[]) (v:=base) (by rwa [blank])
    have e : Possible f (depth p) (leaves p) := by simpa [Sims,blank,spare] using z
    obtain ⟨q,b,c,r⟩ := e
    exact ⟨q,b,by omega,by omega⟩
  rintro ⟨p,a,u,w⟩
  have z := liftPlan (p:=p) h (D:=[]) (v:=base) (by rwa [blank])
  rw [blank] at z
  exact ⟨p,z,u,w⟩

#print axioms budgetLaw
end Guarded
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel

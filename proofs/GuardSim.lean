import GuardLift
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

def Sims (vs : List Nat) (f : Energy) (D : List Nat) (v : Bits) (p : Plan) :=
  Possible (residual f D v) (depth p+spare vs D) (2^spare vs D * leaves p)

theorem stop (h : Guards vs f g) (a : Ready (residual g D v)) :
    Sims vs f D v .leaf := by
  rcases h.2.2 _ _ a with u|u
  · exact ⟨.leaf,u,Nat.zero_le _,by rw [leaves,Nat.mul_one];exact Nat.two_pow_pos _⟩
  obtain ⟨e,b⟩ := fullSize vs
  exact ⟨_,full h.1 (List.subset_append_right D vs) v,by rw [depth];omega,
    by rw [leaves,Nat.mul_one,b];exact Nat.pow_le_pow_right (by decide) u⟩

theorem merge {l r : Plan} (m : i∈vs)
    (a : Sims vs f (i::D) (extend D v i false) l)
    (b : Sims vs f (i::D) (extend D v i true) r) :
    Sims vs f D v (.ask i l r) := by
  obtain ⟨x,c,e,t⟩ := a
  obtain ⟨y,w,g,u⟩ := b
  have z : spare vs (i::D)=spare vs D := by simp [spare,m]
  rw [z] at e t g u
  exact ⟨.ask i x y,by rw [Computes,update,update];exact ⟨c,w⟩,
    by rw [depth,depth];omega,by rw [leaves,leaves,Nat.mul_add];omega⟩

theorem drop (s : Supported vs f) (m : i∉vs) {b : Bool}
    (a : Sims vs f (i::D) (extend D v i b) q)
    (e : depth q+1≤depth p) (w : 2*leaves q≤leaves p) :
    Sims vs f D v p := by
  obtain ⟨x,c,g,u⟩ := a
  rw [← update,ignore s m] at c
  have z : spare vs (i::D)=spare vs D+1 := by simp [spare,m]
  rw [z] at g u
  rw [Nat.pow_succ,Nat.mul_assoc] at u
  exact ⟨x,c,by omega,Nat.le_trans u (Nat.mul_le_mul_left _ w)⟩

theorem simulate (h : Guards vs f g) (a : Valid (residual g D v) p) :
    Sims vs f D v p := by
  induction p generalizing D v with
  | leaf => exact stop h a
  | ask i l r u w =>
    rw [Valid,update,update] at a
    by_cases m : i∈vs
    · exact merge m (u a.1) (w a.2)
    by_cases e : leaves l≤leaves r
    · exact drop h.1 m (u a.1) (by rw [depth];omega) (by rw [leaves];omega)
    exact drop h.1 m (w a.2) (by rw [depth];omega) (by rw [leaves];omega)

#print axioms simulate
end Guarded
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel

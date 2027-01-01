import GuardFile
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

def extend (D : List Nat) (v : Bits) (i : Nat) (b : Bool) :=
  if i∈D then v else setAt v i b

theorem update (f : Energy) (D : List Nat) (v : Bits) (i : Nat) (b : Bool) :
    fix i b (residual f D v)=residual f (i::D) (extend D v i b) := by
  funext x
  unfold fix residual
  apply congrArg f
  funext k
  by_cases e : k=i
  · subst k
    by_cases m : i∈D <;> simp [force,setAt,extend,m]
  by_cases m : i∈D <;> simp [force,setAt,extend,e,m]

theorem ignore (s : Supported vs f) (a : i∉vs) (b : Bool) :
    fix i b (residual f D v)=residual f D v := by
  funext x
  exact s _ _ (fun k m => by simp [force,setAt,show k≠i by rintro rfl;contradiction])

theorem liftPlan (h : Guards vs f g) (a : Computes (residual f D v) p) :
    Valid (residual g D v) p := by
  induction p generalizing D v with
  | leaf => exact h.2.1 _ _ a
  | ask i l r u w =>
    rw [Computes,update,update] at a
    rw [Valid,update,update]
    exact ⟨u a.1,w a.2⟩

def allBits : List Nat → Plan
  | [] => .leaf
  | i::is => .ask i (allBits is) (allBits is)

theorem fullSize (us : List Nat) :
    depth (allBits us)=us.length ∧ leaves (allBits us)=2^us.length := by
  induction us with
  | nil => exact ⟨rfl,rfl⟩
  | cons i us ih =>
    simp [allBits,depth,leaves,ih.1,ih.2,Nat.pow_succ,Nat.mul_two]

theorem full (s : Supported vs f) (m : vs⊆D++us) (v : Bits) :
    Computes (residual f D v) (allBits us) := by
  induction us generalizing D v with
  | nil =>
    intro x y
    exact s _ _ (fun i b => by simp [force,show i∈D by simpa using m b])
  | cons i us ih =>
    have a : vs⊆(i::D)++us := by
      intro j b
      have := m b
      simp at this ⊢
      grind
    rw [allBits,Computes,update,update]
    exact ⟨ih a _,ih a _⟩

#print axioms liftPlan
end Guarded
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel

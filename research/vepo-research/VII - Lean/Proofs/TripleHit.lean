import TripleRows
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

def Hits (vs : List Nat) (f : Energy) (D : SetList) :=
  ∀ i∈vs, ∀ j∈vs, ∀ k∈vs, i∉D → j∉D → k∉D → ∀ x, third f i j k x=0

def Quadratic (f : Energy) (D : SetList) :=
  ∀ v, Pairwise (residual f D v)

theorem mustHit (a : Quadratic f D) (vs : List Nat) : Hits vs f D := by
  intro i _ j _ k _ p q r x
  have e (b : Bool) : force D x (setAt x k b)=setAt x k b := by
    funext l;by_cases m : l=k <;> simp [force,setAt,m,r]
  have t := Adaptive.Sharp.baseDiff (a x) (setAt x k true) (setAt x k false) i j
  rw [intact p q,intact p q,e,e] at t
  rw [third,marginal,t,Int.sub_self]

theorem stableMixed (s : Supported vs f) (i j : Nat) : Supported vs (mixed f i j) := by
  have e : mixed f i j=marginal (marginal f i) j := funext (fun x => (gradient f i j x).symm)
  rw [e]
  exact supported (supported s i) j

theorem fixedPair (s : Supported vs f) (h : Hits vs f D)
    (m : i∈vs) (w : j∈vs) (p : i∉D) (q : j∉D)
    (e : ∀ k∈vs, k∈D → x k=y k) : mixed f i j x=mixed f i j y := by
  refine editAll (P:=fun k => k∈D) (stableMixed s i j) ?_ e
  intro k r b t z
  have l := h i m j w k r p q b z
  unfold third marginal at l
  have u := setSelf z k
  cases c : z k <;> rw [c] at u <;> rw [u] at l <;>
    cases t <;> first | exact congrArg _ u | omega

theorem hitLaw (s : Supported vs f) : Quadratic f D ↔ Hits vs f D := by
  refine ⟨fun a => mustHit a vs,fun h v => ?_⟩
  have g : Supported vs (residual f D v) := fun x y e =>
    s _ _ (fun k m => by simp [force,e k m])
  apply (representation g).mpr
  intro i m j w x
  by_cases p : i∈D
  · rw [heldLeft p,heldLeft p]
  by_cases q : j∈D
  · rw [heldRight q,heldRight q]
  rw [intact p q,intact p q]
  exact fixedPair s h m w p q (fun k _ r => by simp [force,r])

#print axioms hitLaw
end Triples
end PairwiseCost
end Residual
end Alignment
end CutModel

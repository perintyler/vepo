import JointSmallest
import Transfer
namespace Occupancy
namespace Posterior
namespace Combined
open Batch Marginal
open scoped Classical
variable {I X Y Z K C : Type} {is : List I} {obs : I → List X} {key : X → K}
variable {code : X → C} {x y : X} {i j : I}
variable [DecidableEq X]

variable {V : Nat → Prop} {B : Nat} {U Q D M E : Type}
variable (is : List I) (obs : I → List X) (p : Joint.Contract V B U Q D) (H : X → Joint.History V B)

def ticket (x : X) := joint is obs (Joint.code p ∘ H) x

omit [DecidableEq X] in
def respects (is : List I) (obs : I → List X) (key : X → K) :=
  ∀ x, used is obs x → ∀ y, used is obs y → key x=key y →
    Vepo.Agree (Joint.observe p) (H x) (H y)

theorem tagged (key : X → K) :
    refines is obs key (ticket is obs p H) ↔
      respects p H is obs key ∧ universal is obs key := by
  unfold ticket
  rw [minimum]
  simp only [respects,Joint.minimalCode,refines,Function.comp_apply]

theorem collapse {x y : X} (s : Joint.signature (H x)=Joint.signature (H y))
    (u : p.status (H x)=p.status (H y)) :
    ticket is obs p H x=ticket is obs p H y ↔ profile is obs x=profile is obs y := by
  simp only [ticket,joint,Function.comp_apply,Prod.mk.injEq,Joint.factor p _ _ s u,true_and]

theorem usedBound {xs : List X} (q : ∀ x∈xs, used is obs x)
    (r : respects p H is obs key) (u : universal is obs key) :
    (Cache.pack (ticket is obs p H) xs).length≤(Cache.pack key xs).length :=
  length ((tagged is obs p H key).mpr ⟨r,u⟩) q

#print axioms tagged
#print axioms collapse
end Combined
end Posterior
end Occupancy

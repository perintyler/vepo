import JointTicket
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

abbrev Token (U Q D : Type) := Joint.Code U Q D × List Nat

def answer (k : Token U Q D) (q : Q) := Joint.unpack p k.1 q

theorem transfer {src : Cache.Cap X} {dst : Cache.Cap (Token U Q D)}
    (slots : src.entries≤dst.entries) (bytes : src.bytes≤dst.bytes)
    (size : ∀ x, dst.weight (ticket is obs p H x)≤src.weight x)
    (ask : M → Q) (update : M → Except E (Shared.Answer D) → M)
    (m : M) (input : List (Except E X)) (reward : Nat → Nat) (amount n : Nat)
    (h : Cache.Earns src input reward amount) :
    let t := ticket is obs p H
    let stream := input.map (Cache.raw t)
    Cache.Earns dst stream reward amount ∧
    Cache.interact (answer p) ask update m stream=
      Cache.interact (Joint.observe p ∘ H) ask update m input ∧
    universal is (Hall.Seed.Powers.words obs n) (List.map t) := by
  intro t stream
  exact ⟨Cache.earnings t slots bytes size h,
    Cache.adaptive (f:=t) (Joint.observe p ∘ H) (answer p) (fun x q => Joint.correct p (H x) q) ask update m input,
    (Restore.productLaw _).mpr (Or.inr (valid is obs (Joint.code p ∘ H)).2)⟩

#print axioms transfer
end Combined
end Posterior
end Occupancy

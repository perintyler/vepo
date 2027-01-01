import JointWinners
namespace Occupancy
namespace Posterior
namespace Combined
open Batch Marginal
open scoped Classical
variable {I X Y Z K C : Type} {is : List I} {obs : I → List X} {key : X → K}
variable {code : X → C} {x y : X} {i j : I}
variable [DecidableEq X]

open Restore
variable {D : Nat} {other : X → Z}

variable [DecidableEq C]

def chooseKey (is : List I) (obs : I → List X) (code : X → C) (D : Nat) :=
  (winners is obs code D).head?

theorem certified (q : 0<D) {t : X → Option X} (h : chooseKey is obs code D=some t) :
    allowed is obs code D t ∧ top is obs code D t := by
  have u : t∈winners is obs code D := by
    unfold chooseKey at h
    cases e : winners is obs code D with
    | nil => simp [e] at h
    | cons a l =>
      have : a=t := by simpa [e] using h
      simp [this]
  obtain ⟨m,b⟩ := (winnersLaw q).mp u
  exact ⟨((memberLaw q).mp m).2,b⟩

theorem chooseLaw (q : 0<D) :
    (chooseKey is obs code D).isSome=true ↔ best is obs code D := by
  constructor
  · intro h
    obtain ⟨t,e⟩ := Option.isSome_iff_exists.mp h
    exact ⟨_,t,certified q e⟩
  rintro ⟨K,k,a,b⟩
  obtain ⟨t,m,p,_⟩ := represents q a
  have h : t∈winners is obs code D := (winnersLaw q).mpr
    ⟨m,fun Z other r => chain (b Z other r) p⟩
  unfold chooseKey
  cases e : winners is obs code D with
  | nil => simp [e] at h
  | cons => rfl

#print axioms certified
#print axioms chooseLaw
end Combined
end Posterior
end Occupancy

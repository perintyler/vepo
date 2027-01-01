import DoubleLaw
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

namespace Double
variable {z : X} {xs : List X}

theorem pairOK (p : signature is obs code x=signature is obs code y) :
    allowed is obs code 2 (merge [x,y]) := by
  apply doubleLaw.mpr
  constructor
  · intro u _ v _ e
    simp only [mergeEq,List.mem_cons,List.not_mem_nil,or_false] at e
    grind
  intro u _ v _ t e z _ g
  simp only [mergeEq,List.mem_cons,List.not_mem_nil,or_false] at e g
  grind

theorem pairTop : top is obs code 2 key ↔ refines is obs (signature is obs code) key := by
  constructor
  · intro h x a y b e
    exact h _ _ (pairOK e) x a y b (mergeEq.mpr (Or.inr ⟨by simp,by simp⟩))
  exact fun h _ _ p => chain (equal p) h

theorem bestLaw : best is obs code 2 ↔ small is obs (signature is obs code) := by
  constructor
  · rintro ⟨K,k,p,t⟩
    intro x a y b e g z c u
    have h := pairTop.mp t
    exact bounded p x a y b e (h _ a _ b g) z c (h _ c _ a u)
  intro h
  exact ⟨_,_,doubleLaw.mpr ⟨fun _ _ _ _ e => e,h⟩,fun _ _ p => equal p⟩

variable [DecidableEq C]

def check (is : List I) (obs : I → List X) (code : X → C) :=
  let us := support is obs
  let t := signature is obs code
  us.all fun x => us.all fun y => us.all fun z =>
    decide (x≠y → t x=t y → t z=t x → z=x ∨ z=y)

theorem checkLaw : check is obs code=true ↔ best is obs code 2 := by
  simp only [check,support,List.all_eq_true,decide_eq_true_eq,List.mem_eraseDups,
    bestLaw,small,used]
  constructor
  · exact fun h x a y b e g z c => h x a y b z c e g
  exact fun h x a y b z c e g => h x a y b e g z c

#print axioms checkLaw
end Double
end Combined
end Posterior
end Occupancy

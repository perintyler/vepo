import PatternGame
namespace Occupancy
namespace Posterior
open Hall Hall.Seed Hall.Seed.Anonymous Batch Marginal Marginal.Stop Marginal.Stop.Many
open scoped Classical
variable {I X Y Z K : Type} {is js : List I} {obs : I → List X} {key : X → K}
variable {accept : I → Y → Prop} {choices : List Y} {n : Nat} {f g : Int}

open Tables Game
variable [DecidableEq X]

def limited (is : List I) (obs : I → List X) (accept : I → Y → Prop)
    (n : Nat) (f g : Int) :=
  ∃ (Z : Type) (seeds : List Z) (estimate : List I → Z → Y), 0<seeds.length ∧
    ∀ i∈is, g*failures (obs i) n seeds (estimate ∘ pattern is (Powers.words obs n))
      (accept i)≤f*volume (obs i) seeds n

theorem compress (p : admits is obs) (a : adequate is accept choices)
    (base : Y) (q : 0≤g) :
    fits is obs accept n f g ↔ limited is obs accept n f g := by
  constructor
  · intro h
    obtain ⟨l,_,m,w⟩ := yes.mp ((decision p a base q).mpr h)
    refine ⟨_,l,fun js t => t js,m,?_⟩
    intro i r
    have b := w i r
    unfold values pay at b
    rw [addSub,constant,Mean.multiply] at b
    rw [failures,volume]
    simp only [Function.comp_apply] at b ⊢
    grind
  rintro ⟨Z,l,u,m,w⟩
  exact ⟨Z,l,_,m,w⟩

variable [DecidableEq I]

def slow (is : List I) (obs : I → List X) (t : I → Int) (n : Nat) (f g : Int) :=
  decideGame is (plans is (endpoint 0) (answers is t))
    (fun i u => matrix obs t n f g i (u ∘ pattern is (Powers.words obs n)))

theorem slowLaw (p : admits is obs) (t : I → Int) (n : Nat) (f : Int) (q : 0≤g) :
    slow is obs t n f g=check is obs t n f g := by
  apply Bool.eq_iff_iff.mpr
  rw [slow,matrixEq,checkLaw _ _ _ _ _ q]
  exact decision p (endpoints is t) (endpoint 0) q

#print axioms compress
#print axioms slowLaw
end Posterior
end Occupancy

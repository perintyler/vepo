import SeedKeys
namespace Occupancy
namespace Hall
open Batch Marginal
open scoped Classical
variable {I X : Type} {is : List I} {xs : List X} {i : I} {x : X}
variable {need : I → Int} {R : I → X → Prop} {s t : I → Prop}

namespace Seed
variable {Z Y : Type} {obs : I → List X} {accept : I → Y → Prop} {a g n : Nat}
variable {seeds : List Z} {est : X → Z → Y}

def known (obs : I → List X) (i : I) (x : X) := x∈obs i
def copies (obs : I → List X) (i : I) (t : X × Nat) := known obs i t.1
def amount (obs : I → List X) (a : Nat) (i : I) : Int := a*(obs i).length

def enough (is : List I) (obs : I → List X) (a g : Nat) :=
  ∀ s, mass is s (amount obs a)≤g*supply is (known obs) s (keys is obs)

theorem capacity (is : List I) (obs : I → List X) (a g : Nat) :
    enough is obs a g ↔
      ok is (copies obs) (amount obs a) (tickets (keys is obs) g) := by
  unfold enough ok
  have e (s : I → Prop) : supply is (copies obs) s (tickets (keys is obs) g)=
      g*supply is (known obs) s (keys is obs) := by
    rw [supply,total,supply,← Mean.multiply]
    apply addExt
    intro x _
    change add (List.range g) (fun _ => bit (touches is (known obs) s x))=_
    rw [constant,List.length_range]
  simp only [e]

noncomputable def wins (obs : I → List X) (accept : I → Y → Prop) (seeds : List Z)
    (est : X → Z → Y) (i : I) :=
  add (obs i) (fun x => add seeds (fun z => bit (accept i (est x z))))

def achieves (is : List I) (obs : I → List X) (accept : I → Y → Prop)
    (a g : Nat) (seeds : List Z) (est : X → Z → Y) :=
  ∀ i∈is, seeds.length*amount obs a i≤g*wins obs accept seeds est i

def possible (is : List I) (obs : I → List X) (accept : I → Y → Prop) (a g : Nat) :=
  ∃ (Z : Type) (seeds : List Z) (est : X → Z → Y), 0<seeds.length ∧
    achieves is obs accept a g seeds est

def apart (is : List I) (accept : I → Y → Prop) :=
  ∀ i∈is, ∀ j∈is, ∀ y, accept i y → accept j y → i=j

#print axioms capacity
end Seed
end Hall
end Occupancy

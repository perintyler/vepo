import AnonymousLift
namespace Occupancy
namespace Hall
open Batch Marginal
open scoped Classical
variable {I X : Type} {is : List I} {xs : List X} {i : I} {x : X}
variable {need : I → Int} {R : I → X → Prop} {s t : I → Prop}

namespace Seed
variable {Z Y : Type} {obs : I → List X} {accept : I → Y → Prop} {a g n : Nat}
variable {seeds : List Z} {est : X → Z → Y}

namespace Anonymous
variable {D : Nat} {mult : X → Nat}

variable [DecidableEq X]

theorem criterion (d : is.Nodup) (p : ∀ i∈is, consistent mult (obs i))
    (base : Y) (ans : I → Y) (v : ∀ i∈is, accept i (ans i))
    (h : apart is accept) (q : 0<g) (l : 0<D)
    (e : ∀ i∈is, ∀ x∈obs i, mult x ∣ D) :
    let rep := fun i => labeled mult (obs i)
    (possible is obs accept a g ↔ enough is rep a g) ∧
    (possible is obs accept a g ↔
      ∃ est : X → Nat → Y, achieves is obs accept a g (List.range (D*g)) est) := by
  intro rep
  have b : possible is obs accept a g → enough is rep a g := by
    rintro ⟨Z,s,t,r,w⟩
    exact necessary d (fun i _ => unique _ _) h ⟨_,s,_,r,hide obs p w⟩
  have k : enough is rep a g → ∃ est : X → Nat → Y,
      achieves is obs accept a g (List.range (D*g)) est := by
    intro w
    obtain ⟨u,t⟩ := construct d (fun i _ => unique _ _) base ans v w
    exact ⟨_,lift p e base t⟩
  have r : (∃ est : X → Nat → Y, achieves is obs accept a g (List.range (D*g)) est) →
      possible is obs accept a g := by
    rintro ⟨u,t⟩
    exact ⟨_,_,u,by rw [List.length_range];exact Nat.mul_pos l q,t⟩
  exact ⟨⟨b,fun w => r (k w)⟩,⟨fun w => k (b w),r⟩⟩

#print axioms criterion
end Anonymous
end Seed
end Hall
end Occupancy

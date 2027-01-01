import SeedAssign
namespace Occupancy
namespace Hall
open Batch Marginal
open scoped Classical
variable {I X : Type} {is : List I} {xs : List X} {i : I} {x : X}
variable {need : I → Int} {R : I → X → Prop} {s t : I → Prop}

namespace Seed
variable {Z Y : Type} {obs : I → List X} {accept : I → Y → Prop} {a g n : Nat}
variable {seeds : List Z} {est : X → Z → Y}

theorem construct (d : is.Nodup) (p : ∀ i∈is, (obs i).Nodup)
    (base : Y) (ans : I → Y) (v : ∀ i∈is, accept i (ans i)) (h : enough is obs a g) :
    ∃ est : X → Nat → Y, achieves is obs accept a g (List.range g) est := by
  obtain ⟨pick,b⟩ := allocate d (ticketUnique (unique is obs) g) ((capacity is obs a g).mp h)
  refine ⟨read pick ans base,?_⟩
  intro i m
  rw [List.length_range]
  exact Int.mul_le_mul_of_nonneg_left
    (Int.le_trans (b i m) (assigned m (p i m) (v i m) base pick g)) (Int.natCast_nonneg _)

theorem fixedSeed (d : is.Nodup) (p : ∀ i∈is, (obs i).Nodup)
    (base : Y) (ans : I → Y) (v : ∀ i∈is, accept i (ans i))
    (h : apart is accept) (q : 0<g) :
    (possible is obs accept a g ↔ enough is obs a g) ∧
    (possible is obs accept a g ↔
      ∃ est : X → Nat → Y, achieves is obs accept a g (List.range g) est) := by
  have t := construct (a:=a) (g:=g) d p base ans v
  have r := necessary (a:=a) (g:=g) d p h
  have b : (∃ est : X → Nat → Y, achieves is obs accept a g (List.range g) est) →
      possible is obs accept a g := by
    rintro ⟨u,w⟩
    exact ⟨_,_,u,by simpa,w⟩
  exact ⟨⟨r,fun x => b (t x)⟩,⟨fun x => t (r x),b⟩⟩

#print axioms fixedSeed
end Seed
end Hall
end Occupancy

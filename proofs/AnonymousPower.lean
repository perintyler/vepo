import AnonymousFrequency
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

theorem power (d : is.Nodup) (p : ∀ i∈is, consistent mult (obs i))
    (base : Y) (ans : I → Y) (v : ∀ i∈is, accept i (ans i))
    (h : apart is accept) (q : 0<g) (l : 0<D)
    (e : ∀ i∈is, ∀ x∈obs i, mult x ∣ D) (n a : Nat) :
    let sample := Powers.words obs n
    let rep := fun i => labeled (weight mult) (sample i)
    (possible is sample accept a g ↔ enough is rep a g) ∧
    (possible is sample accept a g ↔
      ∃ est : List X → Nat → Y,
        achieves is sample accept a g (List.range (D^n*g)) est) := by
  apply criterion d (fun i m => consistentDraws (p i m) n) base ans v h q (Nat.pow_pos l)
  intro i m x r
  obtain ⟨a,b⟩ := Powers.drawn.mp r
  rw [← a]
  exact divides (fun y z => e i m y (b z))

def common : List Nat → Nat
  | [] => 1
  | x::r => x.lcm (common r)

theorem positive {l : List Nat} (p : ∀ j∈l, 0<j) : 0<common l := by
  induction l with
  | nil => decide
  | cons j l ih =>
    exact Nat.lcm_pos (p j List.mem_cons_self) (ih (fun _ m => p _ (List.mem_cons_of_mem _ m)))

theorem multiple {l : List Nat} {j : Nat} (m : j∈l) : j ∣ common l := by
  induction l with
  | nil => contradiction
  | cons x l ih =>
    rcases List.mem_cons.mp m with rfl|r
    · exact Nat.dvd_lcm_left _ _
    exact Nat.dvd_trans (ih r) (Nat.dvd_lcm_right _ _)

#print axioms power
end Anonymous
end Seed
end Hall
end Occupancy

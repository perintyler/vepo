import SeedLaw
import PolicyMarginal
namespace Occupancy
namespace Hall
open Batch Marginal
open scoped Classical
variable {I X : Type} {is : List I} {xs : List X} {i : I} {x : X}
variable {need : I → Int} {R : I → X → Prop} {s t : I → Prop}

namespace Seed
variable {Z Y : Type} {obs : I → List X} {accept : I → Y → Prop} {a g n : Nat}
variable {seeds : List Z} {est : X → Z → Y}

open Stop.Sharp Stop.Many
variable {target : I → Int} {b : Nat}

theorem distinct [DecidableEq X] (h : ∀ x∈xs, xs.count x=1) : xs.Nodup := by
  induction xs with
  | nil => simp
  | cons x xs ih =>
    have e := h x List.mem_cons_self
    rw [List.count_cons_self] at e
    have m : x∉xs := fun p => by have := List.count_pos_iff.mpr p;omega
    refine List.nodup_cons.mpr ⟨m,ih ?_⟩
    intro z p
    have a : x≠z := by rintro rfl; contradiction
    simpa [List.count_cons,a] using h z (List.mem_cons_of_mem _ p)

theorem drawUnique (d : xs.Nodup) (n : Nat) : (draws xs n).Nodup := by
  induction n with
  | zero => simp [draws]
  | succ n ih =>
    rw [draws]
    apply List.pairwise_flatMap.mpr
    constructor
    · intro x _
      apply List.pairwise_map.mpr
      exact List.Pairwise.imp (fun h e => h (List.cons.inj e).2) ih
    apply List.Pairwise.imp _ d
    intro x y h u m v k
    obtain ⟨z,_,rfl⟩ := List.mem_map.mp m
    obtain ⟨w,_,rfl⟩ := List.mem_map.mp k
    exact fun e => h (List.cons.inj e).1

theorem indexed [DecidableEq X] (xs : List X) (n : Nat) : (draws (report xs) n).Nodup :=
  drawUnique (distinct (fun _ m => atMostOne xs (fun x => xs.count x) 0 m)) n

#print axioms indexed
end Seed
end Hall
end Occupancy

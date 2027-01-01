import SuffixAdditive
import JointComponents
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

variable {f : Bits → Int} {i j : Nat} {vs : List Nat} {x y : Bits} {tag : Nat → Nat}

open Occupancy.Posterior.Combined
variable {ss : List Site}

def edges (t : Word) (ss : List Site) : List (List Nat) :=
  let vs := (ss.map Site.i).eraseDups
  vs.flatMap (fun i => (vs.filter (fun j =>
    (interactions t ss i j).any (fun d => decide (d≠0)))).map (fun j => [i,j]))

theorem edgeLaw {s : List Nat} : s∈edges t ss ↔
    ∃ i∈ss.map Site.i, ∃ j∈ss.map Site.i, (∃ x, mixed (energy t ss) i j x≠0) ∧ s=[i,j] := by
  simp only [edges,List.mem_flatMap,List.mem_eraseDups,List.mem_map,List.mem_filter,
    List.any_eq_true,decide_eq_true_eq,interactionsLaw]
  constructor
  · rintro ⟨a,h,b,⟨u,d,⟨x,rfl⟩,n⟩,rfl⟩
    exact ⟨a,h,b,u,⟨x,n⟩,rfl⟩
  rintro ⟨a,h,b,u,⟨x,n⟩,rfl⟩
  exact ⟨a,h,b,⟨u,_,⟨x,rfl⟩,n⟩,rfl⟩

theorem partsLaw :
    Additive (ss.map Site.i) (energy t ss) tag ↔ constantOn (edges t ss) tag := by
  rw [additiveLaw (energySupport t ss)]
  constructor
  · intro r l m
    obtain ⟨a,h,b,u,⟨x,n⟩,rfl⟩ := edgeLaw.mp m
    have e : tag a=tag b := Classical.byContradiction (fun d => n (r _ h _ u d x))
    simp only [List.mem_cons,List.not_mem_nil,or_false]
    grind
  intro r a h b u d x
  exact Classical.byContradiction (fun n => d (r _
    (edgeLaw.mpr ⟨a,h,b,u,⟨x,n⟩,rfl⟩) a (by simp) b (by simp)))

def groups (t : Word) (ss : List Site) :=
  label (components (ss.map Site.i) (edges t ss))

theorem included (ss : List Site) (i : Nat) :
    used [ss.map Site.i] id i ↔ i∈ss.map Site.i := by simp [used]

theorem endpoints {s : List Nat} (m : s∈edges t ss) (k : Nat) (q : k∈s) :
    used [ss.map Site.i] id k := by
  obtain ⟨a,h,b,u,_,rfl⟩ := edgeLaw.mp m
  rw [included]
  simp at q
  rcases q with rfl|rfl <;> assumption

theorem decomposes (t : Word) (ss : List Site) :
    Additive (ss.map Site.i) (energy t ss) (groups t ss) :=
  partsLaw.mpr (united (fun i => (included ss i).mp) (fun _ => endpoints))

theorem finestLaw :
    Additive (ss.map Site.i) (energy t ss) tag ↔
    ∀ i∈ss.map Site.i, ∀ j∈ss.map Site.i, groups t ss i=groups t ss j → tag i=tag j := by
  rw [partsLaw]
  constructor
  · intro h i p j q
    exact finest (fun i => (included ss i).mp) (fun _ => endpoints) h
      i ((included ss i).mpr p) j ((included ss j).mpr q)
  intro h s m i p j q
  exact h i ((included ss i).mp (endpoints m i p)) j ((included ss j).mp (endpoints m j q))
    (partsLaw.mp (decomposes t ss) s m i p j q)

#print axioms decomposes
#print axioms finestLaw
end Residual
end Alignment
end CutModel

import RareSmall
import RenameKeys
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Rare
variable {m i : Nat} {us vs : List Nat}

open BinaryMenu

def encoded (m : Nat) (tail : List Nat) :=
  run (menus (m+4) 0 (twins m++tail)) ((2*m+10)+(2*m+10+(m+4)+1))

def label (m : Nat) := code (2*m+10) (m+4)

theorem realize (h : vs=left ∨ vs=right) (m : Nat) :
    (menus (m+4) 0 (twins m++vs)).length=2*m+10 ∧
    Long (menus (m+4) 0 (twins m++vs)) (2*m+10+(m+4)+1) ∧
    encoded m vs=(twins m++vs).map (label m) := by
  have l : (twins m++vs).length=2*m+10 := by
    rw [List.length_append,size]
    rcases h with rfl|rfl <;> rfl
  have a : ∀ x∈twins m++vs, x≤m+4 := by
    intro x w
    rcases List.mem_append.mp w with t|t
    · exact Nat.le_of_lt (range t).2
    rcases h with rfl|rfl
    · simp [left] at t;omega
    simp [right] at t;omega
  have p := aligned a 0
  have v := representation a
  rw [l] at p v
  simp only [Nat.zero_add] at p
  exact ⟨p.1,p.2,v⟩

theorem mapGain {X Y : Type} [DecidableEq X] [DecidableEq Y] {f : X → Y}
    (h : Embeds f) (xs : List X) (b : Nat) :
    gain (xs.map f) b=gain xs b := by
  rw [← gainLaw,← gainLaw,List.length_map,transfer h,transfer h]

theorem noOverlap (m : Nat) (w : ∀ x∈us, x∉vs) :
    ∀ x∈us.map (label m), x∉vs.map (label m) := by
  intro x a t
  obtain ⟨y,l,rfl⟩ := List.mem_map.mp a
  obtain ⟨z,k,e⟩ := List.mem_map.mp t
  exact w y l ((inject _ _ _ _).mp e ▸ k)

#print axioms realize
#print axioms mapGain
end Rare
end Marginal
end Occupancy

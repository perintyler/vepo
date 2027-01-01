import AnonymousPower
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
open Stop.Sharp Stop.Many

def scale (is : List I) (pop : I → List X) :=
  common (is.flatMap (fun i => (counted (pop i)).map Prod.snd))

theorem validScale (is : List I) (pop : I → List X) :
    0<scale is pop ∧ ∀ i∈is, ∀ x∈counted (pop i), x.2 ∣ scale is pop := by
  constructor
  · apply positive
    intro k m
    obtain ⟨i,_,r⟩ := List.mem_flatMap.mp m
    obtain ⟨x,p,rfl⟩ := List.mem_map.mp r
    rw [← countValue p]
    exact List.count_pos_iff.mpr p
  intro i m x r
  exact multiple (List.mem_flatMap.mpr ⟨i,m,List.mem_map.mpr ⟨x,r,rfl⟩⟩)

def can (is : List I) (pop : I → List X) (b n : Nat) :=
  ∃ (Z : Type) (seeds : List Z) (est : List (X × Nat) → Z → Int × Int),
    0<seeds.length ∧ ∀ i∈is, succeeds (counted (pop i)) n seeds est (gain (pop i) b)

theorem countedSeeds (pop : I → List X) (b n : Nat)
    (d : is.Nodup)
    (h : ∀ i∈is, ∀ j∈is, i≠j → ¬intersects (gain (pop i) b) (gain (pop j) b)) :
    (can is pop b n ↔
      enough is (fun i => labeled (weight Prod.snd) (draws (counted (pop i)) n)) 2 3) ∧
    (can is pop b n ↔
      ∃ est : List (X × Nat) → Nat → Int × Int, ∀ i∈is,
        succeeds (counted (pop i)) n (List.range (scale is pop^n*3)) est (gain (pop i) b)) := by
  let ok := fun i => quarter (gain (pop i) b)
  let ans := fun i => (gain (pop i) b,(1:Int))
  have v (i) (_ : i∈is) : ok i (ans i) := by
    have := nonneg (pop i) b
    simp [ok,ans,quarter];omega
  have e : Seed.apart is ok := by
    intro i m j k y p q
    apply Classical.byContradiction
    intro w
    exact h i m j k w ((compatible (nonneg _ _) (nonneg _ _)).mp ⟨y,p,q⟩)
  obtain ⟨p,r⟩ := validScale is pop
  have z := power (g:=3) (obs:=fun i => counted (pop i)) (mult:=Prod.snd)
    d (fun _ _ _ m => (countValue m).symm) (0,1) ans v e (by decide) p r n 2
  unfold Powers.words at z
  simpa only [can,possible,ok,third] using z

#print axioms countedSeeds
end Anonymous
end Seed
end Hall
end Occupancy

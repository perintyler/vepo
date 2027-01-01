import WindowMass
namespace EndTrim
namespace Layers
namespace Window
open Graph Tags
open scoped Classical
variable {m n g q x y i j k l : Nat} {xs ys : List Nat}
variable {G : Nat → Nat → Prop}

variable {ms w u v : Word} {r s D K P : Nat} {A : Nat → Prop}

theorem standardSlot : x∈slots (standard ms) ↔ ∃ j, ms[j]?=some true ∧ x=2*j+1 := by
  rw [slotLaw]
  induction ms generalizing x with
  | nil => simp [standard]
  | cons b ms ih =>
    constructor
    · match x with
      | 0 => simp [standard]
      | 1 => exact fun h => ⟨0,h,rfl⟩
      | x+2 =>
        intro h
        obtain ⟨j,y,t⟩ := (ih (x:=x)).mp h
        exact ⟨j+1,y,by omega⟩
    rintro ⟨j,h,rfl⟩
    cases j with
    | zero => exact h
    | succ j =>
      rw [show 2*(j+1)+1=2*j+1+2 by omega]
      exact (ih (x:=2*j+1)).mpr ⟨j,h,rfl⟩

def cell (q x : Nat) := 4*q+2*x+1

theorem shifted (a : i≤q) :
    cell q x∈slots (mask ms q i) ↔ ms[x+i]?=some true := by
  rw [mask,place,paddedSlot]
  constructor
  · rintro ⟨r,h,y⟩
    obtain ⟨j,b,t⟩ := standardSlot.mp h
    unfold cell at y
    rwa [show x+i=j by omega]
  intro y
  exact ⟨_,standardSlot.mpr ⟨x+i,y,rfl⟩,by unfold cell;omega⟩

#print axioms shifted
end Window
end Layers
end EndTrim

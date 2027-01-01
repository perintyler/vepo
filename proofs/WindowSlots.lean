import WindowCell
namespace EndTrim
namespace Layers
namespace Window
open Graph Tags
open scoped Classical
variable {m n g q x y i j k l : Nat} {xs ys : List Nat}
variable {G : Nat → Nat → Prop}

variable {ms w u v : Word} {r s D K P : Nat} {A : Nat → Prop}

def avoids (ms : Word) (ys : List Nat) (x : Nat) := ∀ i∈ys, ms[x+i]?≠some false

theorem endFits (h : fits q xs) : fits q (endsAt q xs) := by
  intro i t
  rcases List.mem_cons.mp t with rfl|y
  · omega
  exact withEnd h _ y

theorem sharedSlot (h : fits q xs) :
    r∈slots (shared ms q xs) ↔
      ∃ x, x<width ms q ∧ avoids ms (endsAt q xs) x ∧ r=cell q x := by
  rw [shared,combineSlots]
  change (∀ i∈endsAt q xs, r∈slots (mask ms q i)) ↔ _
  constructor
  · intro t
    obtain ⟨j,v,e⟩ := paddedSlot.mp (t 0 List.mem_cons_self)
    obtain ⟨x,b,f⟩ := standardSlot.mp v
    have y : r=cell q x := by unfold cell;omega
    rw [y] at t ⊢
    have z := (shifted (Nat.le_refl q)).mp (t q (by simp [endsAt]))
    obtain ⟨a,_⟩ := List.getElem?_eq_some_iff.mp z
    refine ⟨x,by unfold width;omega,?_,rfl⟩
    intro i u
    rw [(shifted (endFits h i u)).mp (t i u)]
    simp
  rintro ⟨x,b,t,rfl⟩ i u
  have e := endFits h i u
  have a := t i u
  have l : x+i<ms.length := by unfold width at b;omega
  rw [shifted e,List.getElem?_eq_getElem l]
  rw [List.getElem?_eq_getElem l] at a
  cases z : ms[x+i] <;> simp [z] at a ⊢

#print axioms sharedSlot
end Window
end Layers
end EndTrim

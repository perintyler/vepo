import WindowSlots
namespace EndTrim
namespace Layers
namespace Window
open Graph Tags
open scoped Classical
variable {m n g q x y i j k l : Nat} {xs ys : List Nat}
variable {G : Nat → Nat → Prop}

variable {ms w u v : Word} {r s D K P : Nat} {A : Nat → Prop}

def marked (ms : Word) (i x : Nat) := ms[x+i]?=some false
abbrev cells (ms : Word) (q : Nat) := List.range (width ms q)
abbrev anyCell (_ : Nat) := True

theorem freeCount (h : fits q xs) :
    ((shared ms q xs).count true : Int)=
      avoid (cells ms q) anyCell (marked ms) (endsAt q xs) := by
  let ys := (cells ms q).filter fun i => decide (avoids ms (endsAt q xs) i)
  have t : ys.Nodup := List.Pairwise.filter _ List.nodup_range
  have b : (ys.map (cell q)).Nodup := injMap _ t (by
    intro a _ b _ e
    unfold cell at e;omega)
  have e : (slots (shared ms q xs)).length=(ys.map (cell q)).length := by
    apply cardinal (slotUnique _) b
    intro r
    simp only [sharedSlot h,ys,cells,List.mem_map,List.mem_filter,List.mem_range,decide_eq_true_eq]
    constructor
    · rintro ⟨x,a,v,rfl⟩;exact ⟨x,⟨a,v⟩,rfl⟩
    rintro ⟨x,⟨a,v⟩,rfl⟩;exact ⟨x,a,v,rfl⟩
  rw [slotSize,List.length_map] at e
  rw [e]
  have z : avoids ms (endsAt q xs)=
      (fun x => anyCell x ∧ ∀ i∈endsAt q xs, ¬marked ms i x) := by
    funext x;simp [avoids,anyCell,marked]
  rw [avoid,←z];rfl

#print axioms freeCount
end Window
end Layers
end EndTrim

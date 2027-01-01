import EndSlots
namespace EndTrim
open scoped Classical
variable {X : Type} {R : X → Nat → Nat → Prop} {x : X} {i j a b : Nat}

variable {d h k n : Nat} {ms ns : List Bool} {w u v : Word}

def grid (a n : Nat) := (List.range n).map (fun i => a+2*i+1)

theorem gridLaw : i∈grid a n ↔ a<i ∧ i≤a+2*n ∧ i%2≠a%2 := by
  simp only [grid,List.mem_map,List.mem_range]
  constructor
  · rintro ⟨j,h,rfl⟩;omega
  intro h
  exact ⟨(i-a-1)/2,by omega,by omega⟩

theorem gridSize (a n : Nat) : (grid a n).length=n ∧ (grid a n).Nodup :=
  ⟨by simp [grid],List.Pairwise.map _ (fun i j h z => h (by omega)) List.nodup_range⟩

theorem slotAppend : i∈slots (u++v) ↔ i∈slots u ∨ ∃ j∈slots v, i=u.length+j := by
  simp only [slotLaw,List.getElem?_append]
  split
  · rename_i h
    simp only [List.getElem?_eq_getElem h]
    exact ⟨Or.inl,fun e => e.resolve_right (by rintro ⟨j,_,q⟩;omega)⟩
  rename_i h
  rw [List.getElem?_eq_none (by omega : u.length≤i)]
  constructor
  · exact fun e => .inr ⟨_,e,by omega⟩
  rintro (e|⟨j,e,rfl⟩)
  · contradiction
  simpa using e

theorem zeroSlot (i a : Nat) : i∉slots (pad a) := by
  simp [slotLaw,pad,List.getElem?_replicate]

theorem paddedSlot :
    i∈slots (pad a ++ v ++ pad b) ↔ ∃ j∈slots v, i=a+j := by
  simp [slotAppend,zeroSlot,show (pad a).length=a by simp [pad]]

theorem noShort (p : Pattern ms 0 v) : slots v⊆grid 0 ms.length := by
  generalize h : 0=d at p
  induction p with
  | nil => exact List.nil_subset _
  | short => omega
  | long _ ih =>
    intro i m
    simp only [slots,List.mem_map] at m
    obtain ⟨_,⟨j,e,rfl⟩,rfl⟩ := m
    have := gridLaw.mp (ih h e)
    rw [gridLaw,List.length_cons];omega
  | bit _ ih =>
    intro i m
    simp only [slots,List.mem_map,List.mem_cons] at m
    obtain ⟨_,e,rfl⟩ := m
    rw [gridLaw,List.length_cons]
    rcases e with rfl|⟨j,e,rfl⟩
    · omega
    have := gridLaw.mp (ih h e)
    omega

#print axioms noShort
end EndTrim

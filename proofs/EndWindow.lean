import EndGrid
namespace EndTrim
open scoped Classical
variable {X : Type} {R : X → Nat → Nat → Prop} {x : X} {i j a b : Nat}

variable {d h k n : Nat} {ms ns : List Bool} {w u v : Word}

variable {q g : Nat}

def overlap (q : Nat) (u v : Word) :=
  meet (pad (2*q) ++ u ++ pad (4*q)) (pad (4*q) ++ v ++ pad (2*q))

theorem window (p : Pattern ms 0 u) (r : Pattern ms 0 v) :
    slots (overlap q u v)⊆grid (4*q) (ms.length-q) := by
  intro i h
  obtain ⟨a,b⟩ := common.mp h
  obtain ⟨j,m,e⟩ := paddedSlot.mp a
  obtain ⟨k,t,z⟩ := paddedSlot.mp b
  have := gridLaw.mp (noShort p m)
  have := gridLaw.mp (noShort r t)
  rw [gridLaw]
  omega

def strip : Nat → Word
  | 0 => []
  | n+1 => false::true::strip n

theorem stripLaw (n : Nat) :
    (strip n).length=2*n ∧ ∀ i, i∈slots (strip n) ↔ i∈grid 0 n := by
  induction n with
  | zero => simp [strip,slots,grid]
  | succ n ih =>
    refine ⟨by rw [strip,List.length_cons,List.length_cons,ih.1];omega,fun i => ?_⟩
    simp only [strip,slots,List.mem_map,List.mem_cons,ih.2,gridLaw]
    constructor
    · rintro ⟨_,rfl|⟨j,h,rfl⟩,rfl⟩ <;> omega
    intro h
    by_cases m : i=1
    · exact ⟨0,Or.inl rfl,m.symm⟩
    exact ⟨i-1,Or.inr ⟨i-2,by omega,by omega⟩,by omega⟩

theorem switched {l r : Word} (a : i∈slots (l++strip n++r))
    (b : l.length≤i) (c : i<l.length+2*n) : i%2≠l.length%2 := by
  rw [slotAppend] at a
  rcases a with a|⟨j,_,h⟩
  · rw [slotAppend] at a
    rcases a with a|⟨j,h,e⟩
    · rw [slotLaw,List.getElem?_eq_none b] at a;contradiction
    have := gridLaw.mp (((stripLaw _).2 j).mp h);omega
  rw [List.length_append,(stripLaw _).1] at h;omega

#print axioms window
end EndTrim

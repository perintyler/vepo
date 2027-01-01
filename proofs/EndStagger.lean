import EndChain
namespace EndTrim
open scoped Classical
variable {X : Type} {R : X → Nat → Nat → Prop} {x : X} {i j a b : Nat}

variable {d h k n : Nat} {ms ns : List Bool} {w u v : Word}

def twoRuns (a b : Nat) := strip a ++ [false] ++ strip b

theorem twoSlots : i∈slots (twoRuns a b) ↔ i∈grid 0 a ∨ i∈grid (2*a+1) b := by
  simp only [twoRuns,slotAppend,(stripLaw _).2,gridLaw,List.length_append,
    List.length_cons,List.length_nil,(stripLaw _).1]
  have z (j : Nat) : j∉slots [false] := by simp [slots]
  simp only [z,false_and,exists_false,or_false]
  constructor
  · rintro (h|⟨j,t,e⟩) <;> omega
  rintro (h|h)
  · exact Or.inl h
  exact Or.inr ⟨i-(2*a+1),by omega,by omega⟩

theorem stagger : i∈survivors (twoRuns a b) (2*n) ↔
    i∈grid (2*n) (a-n) ∨ i∈grid (2*a+1+2*n) (b-n) := by
  simp only [survivors,List.mem_filter,decide_eq_true_eq,twoSlots,gridLaw]
  constructor
  · rintro ⟨h,j,t,e⟩;omega
  intro h
  exact ⟨by omega,i-2*n,by omega,by omega⟩

#print axioms stagger
end EndTrim

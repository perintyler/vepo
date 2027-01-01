import GraphFlip
namespace EndTrim
namespace Layers
namespace Graph
open scoped Classical
variable {m n g q x y i j k l : Nat} {xs ys : List Nat}
variable {G : Nat → Nat → Prop}

def lift (m g : Nat) (xs : List Nat) := xs.map (anchor m g)

def clique (m n : Nat) (G : Nat → Nat → Prop) (xs : List Nat) :=
  xs∈picks n (List.range m) ∧ xs.Pairwise G

def full (m g n : Nat) (G : Nat → Nat → Prop) (xs : List Nat) :=
  xs∈picks n (shifts (stop m g)) ∧ admissible m g G xs

theorem anchorLT : anchor m g i<anchor m g j ↔ i<j := by
  constructor
  · intro e
    rcases Nat.lt_trichotomy i j with h|h|h
    · exact h
    · subst i;omega
    have := gap (m:=m) (g:=g) h;omega
  intro h
  have := gap (m:=m) (g:=g) h;omega

theorem inside (h : i<m) : 0<anchor m g i ∧ anchor m g i<stop m g := by
  have := positive m g
  have := band (g:=g) h
  unfold stop;omega

theorem forward (h : clique m n G xs) : full m g n G (lift m g xs) := by
  obtain ⟨t,u,v⟩ := vertices.mp h.1
  refine ⟨interior.mpr ⟨by simp [lift,t],?_,?_⟩,?_,?_⟩
  · simp only [Inc,lift,List.pairwise_map,anchorLT];exact u
  · intro y a
    obtain ⟨i,s,rfl⟩ := List.mem_map.mp a
    exact inside (v i s)
  · intro y a
    obtain ⟨i,s,rfl⟩ := List.mem_map.mp a
    have b := inside (g:=g) (v i s)
    exact (validLaw b.1 b.2).mpr (Or.inl ⟨i,v i s,rfl⟩)
  rw [lift,List.pairwise_map]
  apply (List.pairwise_and_iff.mpr ⟨u,h.2⟩).imp_of_mem
  intro i j a b y
  exact (sameSide y.1 (v j b)).mpr y.2

theorem backward (b : ∀ i∈xs, i<m) (h : full m g n G (lift m g xs)) :
    clique m n G xs := by
  obtain ⟨t,u,_⟩ := interior.mp h.1
  simp only [Inc,lift,List.pairwise_map,anchorLT] at u
  refine ⟨vertices.mpr ⟨by simpa [lift] using t,u,b⟩,?_⟩
  have v := List.pairwise_map.mp h.2.2
  apply (List.pairwise_and_iff.mpr ⟨u,v⟩).imp_of_mem
  intro i j r s y
  exact (sameSide y.1 (b j s)).mp y.2

#print axioms backward
end Graph
end Layers
end EndTrim

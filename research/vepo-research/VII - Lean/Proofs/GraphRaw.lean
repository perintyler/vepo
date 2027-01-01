import GraphDecoder
namespace EndTrim
namespace Layers
namespace Graph
open scoped Classical
variable {m n g q x y i j k l : Nat} {xs ys : List Nat}
variable {G : Nat → Nat → Prop}

abbrev Network := Nat → Nat → Bool
def edge (E : Network) (i j : Nat) := E i j=true

def raw (m g : Nat) (E : Network) : Nat → List Nat
  | 0 => [stop m g]
  | n+1 => anchor m g n :: other m g n ::
      (((List.range n).filter (fun i => E i n)).map (fun i => anchor m g n-anchor m g i) ++
        raw m g E n)

def distances (m g : Nat) (E : Network) := (raw m g E m).eraseDups

theorem rawSize (m g n : Nat) (E : Network) :
    (raw m g E n).length≤pairs n := by
  induction n with
  | zero => exact Nat.le_refl _
  | succ n ih =>
    have h := List.length_filter_le (fun i => E i n) (List.range n)
    rw [List.length_range] at h
    rw [raw,List.length_cons,List.length_cons,List.length_append,List.length_map,pairs]
    omega

theorem rawLaw (m g n : Nat) (E : Network) :
    x∈raw m g E n ↔ x=stop m g ∨ (∃ i<n, x=anchor m g i) ∨ (∃ i<n, x=other m g i) ∨
      ∃ i j, i<j ∧ j<n ∧ edge E i j ∧ x=anchor m g j-anchor m g i := by
  induction n with
  | zero => simp [raw]
  | succ n ih =>
    simp only [raw,List.mem_cons,List.mem_append,List.mem_map,List.mem_filter,List.mem_range,ih]
    unfold edge
    constructor
    · rintro (rfl|rfl|⟨i,⟨a,b⟩,rfl⟩|e|⟨i,t,rfl⟩|⟨i,t,rfl⟩|⟨i,j,u,v,y,rfl⟩)
      · exact Or.inr (Or.inl ⟨n,by omega,rfl⟩)
      · exact Or.inr (Or.inr (Or.inl ⟨n,by omega,rfl⟩))
      · exact Or.inr (Or.inr (Or.inr ⟨i,n,a,by omega,b,rfl⟩))
      · exact Or.inl e
      · exact Or.inr (Or.inl ⟨i,by omega,rfl⟩)
      · exact Or.inr (Or.inr (Or.inl ⟨i,by omega,rfl⟩))
      exact Or.inr (Or.inr (Or.inr ⟨i,j,u,by omega,y,rfl⟩))
    rintro (e|⟨i,t,rfl⟩|⟨i,t,rfl⟩|⟨i,j,u,v,y,rfl⟩)
    · simp [e]
    · by_cases z : i=n
      · simp [z]
      exact .inr (.inr (.inr (.inr (.inl ⟨i,by omega,rfl⟩))))
    · by_cases z : i=n
      · simp [z]
      exact .inr (.inr (.inr (.inr (.inr (.inl ⟨i,by omega,rfl⟩)))))
    by_cases z : j=n
    · subst j;exact .inr (.inr (.inl ⟨i,⟨u,y⟩,rfl⟩))
    exact .inr (.inr (.inr (.inr (.inr (.inr ⟨i,j,u,by omega,y,rfl⟩)))))

#print axioms rawLaw
end Graph
end Layers
end EndTrim

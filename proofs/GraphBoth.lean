import GraphLift
namespace EndTrim
namespace Layers
namespace Graph
open scoped Classical
variable {m n g q x y i j k l : Nat} {xs ys : List Nat}
variable {G : Nat → Nat → Prop}

theorem reflected (h : full m g n G xs) : full m g n G (flip (stop m g) xs) :=
  ⟨flipPick h.1,flipGood h.1 h.2⟩

theorem bothWays : full m g n G ys ↔
    ∃ xs, clique m n G xs ∧ (lift m g xs=ys ∨ flip (stop m g) (lift m g xs)=ys) := by
  constructor
  · intro h
    rcases splitZone h.1 h.2 with a|a
    · obtain ⟨xs,b,rfl⟩ := preimage a
      exact ⟨xs,backward b h,Or.inl rfl⟩
    have f : zone m (anchor m g) (flip (stop m g) ys) := by
      intro i y
      obtain ⟨j,p,rfl⟩ := List.mem_map.mp y
      obtain ⟨k,u,rfl⟩ := a _ (List.mem_reverse.mp p)
      exact ⟨k,u,reflect u⟩
    obtain ⟨xs,b,e⟩ := preimage f
    change flip (stop m g) ys=lift m g xs at e
    exact ⟨xs,backward b (e ▸ reflected h),Or.inr (by rw [←e,back h.1])⟩
  rintro ⟨xs,c,rfl|rfl⟩
  · exact forward c
  exact reflected (forward c)

theorem apart (t : 0<n) (h : clique m n G xs) (b : clique m n G ys) :
    lift m g xs≠flip (stop m g) (lift m g ys) := by
  intro e
  obtain ⟨v,_,z⟩ := vertices.mp h.1
  obtain ⟨i,a⟩ := List.exists_mem_of_ne_nil xs (show xs≠[] by rintro rfl;simp at v;omega)
  have p : anchor m g i∈lift m g xs := List.mem_map_of_mem a
  rw [e] at p
  obtain ⟨x,y,u⟩ := List.mem_map.mp p
  obtain ⟨j,s,rfl⟩ := List.mem_map.mp (List.mem_reverse.mp y)
  have k := (vertices.mp b.1).2.2 j s
  exact Nat.ne_of_lt (separated (G:=G) (g:=g) (z i a) k).1 u.symm

#print axioms bothWays
#print axioms apart
end Graph
end Layers
end EndTrim

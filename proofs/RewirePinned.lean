import RewireRoute
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}

theorem descend (h : ∀ i, Faster E F i c) (s : Sum (row I E) w c n) :
    ∃ k, Sum (row I F) w c k ∧ k≤n := by
  induction w generalizing n with
  | nil => exact ⟨n,s,Nat.le_refl _⟩
  | cons i w ih =>
    obtain ⟨a,b,⟨p,u⟩,v,rfl⟩ := s
    obtain ⟨a',t,l⟩ := h i a u
    obtain ⟨b',r,e⟩ := ih v
    exact ⟨_,⟨_,_,⟨p,t⟩,r,rfl⟩,Nat.add_le_add l e⟩

theorem pinned (h : ∀ i, Faster E F i c) (s : Sum (row I E) w c n)
    (lower : ∀ k, Sum (row I F) w c k → n≤k) (u : x ∈ w) :
    ∃ k, Near E x c k ∧ Near F x c k := by
  induction w generalizing n with
  | nil => simp at u
  | cons i w ih =>
    obtain ⟨a,b,⟨p,t⟩,v,rfl⟩ := s
    obtain ⟨a',r,l⟩ := h i a t
    obtain ⟨b',y,e⟩ := descend h v
    rcases List.mem_cons.mp u with rfl|u
    · have f (k) (q : Route F x c k) : a≤k := by
        have := lower (k+b') ⟨_,_,⟨p,q⟩,y,rfl⟩
        omega
      have g := Nat.le_antisymm l (f a' r)
      subst a'
      refine ⟨a,⟨t,?_⟩,r,f⟩
      intro k q
      obtain ⟨_,z,d⟩ := h _ _ q
      exact Nat.le_trans (f _ z) d
    refine ih v (fun k q => ?_) u
    have := lower (a'+k) ⟨_,_,⟨p,r⟩,q,rfl⟩
    omega

theorem single (o : One E F y)
    (v : Best (row I E) w c n) (t : Best (row I F) w c n) (u : x∈w) :
    ∃ k, Near E x c k ∧ Near F x c k := by
  rcases column o c with h|h
  · exact pinned h v.1 (fun k r => by have := t.2 _ k r;unfold Before at this;omega) u
  obtain ⟨k,a,b⟩ := pinned h t.1 (fun k r => by have := v.2 _ k r;unfold Before at this;omega) u
  exact ⟨k,b,a⟩

#print axioms single
end Rewire
end Envelope

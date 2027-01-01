import LinearLayer
namespace Envelope
namespace Rewire
namespace Linear
variable {E F G D : Graph} {I P Q A C : Nat → Prop} {w : Word}
  {x y i j k d n a b c B t : Nat}

def Below (I : Nat → Prop) (D : Graph) (y : Nat) (E : Graph) (j : Nat) :=
  ∀ i, I i → ∀ n, Route D i y n → ∃ k, Route E i j k ∧ k≤n

def Safe (I : Nat → Prop) (E F D : Graph) :=
  ∀ y, ∃ j≤y, Below I D y E j ∨ Below I D y F j

def Keeps (I : Nat → Prop) (E D : Graph) :=
  ∀ i j n, Marks I E i j n → Route D i j n

theorem lowerSum (p : Below I D y E j) (s : Sum (row I D) w y n) :
    ∃ k, Sum (row I E) w j k ∧ k≤n := by
  induction w generalizing n with
  | nil => exact ⟨_,s,Nat.le_refl _⟩
  | cons x w ih =>
    obtain ⟨a,b,⟨v,r⟩,u,rfl⟩ := s
    obtain ⟨d,h,l⟩ := p x v a r
    obtain ⟨k,t,z⟩ := ih u
    exact ⟨_,⟨_,_,⟨v,h⟩,t,rfl⟩,Nat.add_le_add l z⟩

theorem survive (g : Keeps I E D) (s : Sum (row I E) w c n)
    (v : ∀ i∈w, Cells.Active I (row I E) i c) :
    ∃ k, Sum (row I D) w c k ∧ k≤n := by
  induction w generalizing n with
  | nil => exact ⟨_,s,Nat.le_refl _⟩
  | cons x w ih =>
    obtain ⟨a,b,⟨p,r⟩,u,rfl⟩ := s
    obtain ⟨k,t,z⟩ := ih u (fun _ h => v _ (List.mem_cons_of_mem _ h))
    obtain ⟨d,l⟩ := nearest r
    exact ⟨_,⟨d,k,⟨p,g _ _ _ ⟨v x (by simp),l⟩⟩,t,rfl⟩,Nat.add_le_add (l.2 _ r) z⟩

theorem preserve (p : Pure I (row I E) (row I F)) (s : Safe I E F D) (g : Keeps I E D) :
    Pure I (row I E) (row I D) := by
  intro w o l
  have f : Improves (row I E) (row I D) w := by
    intro j n t
    obtain ⟨c,k,h⟩ := attain t
    have a := h.2 _ _ t
    obtain ⟨_,u,b⟩ := survive g h.1 (fun i v => ⟨w,o,⟨l,k,h⟩,v⟩)
    exact ⟨_,_,u,by unfold Before at *;omega⟩
  have r : Improves (row I D) (row I E) w := by
    intro y n t
    obtain ⟨j,a,u|v⟩ := s y
    · obtain ⟨k,h,z⟩ := lowerSum u t
      exact ⟨_,_,h,by unfold Before;omega⟩
    obtain ⟨k,h,z⟩ := lowerSum v t
    obtain ⟨c,d,b⟩ := attain h
    have := b.2 _ _ h
    exact ⟨_,_,((p w o l c d).mpr b).1,by unfold Before at *;omega⟩
  exact fun _ _ => ⟨transfer f r,transfer r f⟩

#print axioms preserve
end Linear
end Rewire
end Envelope

import RewireProjection
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

theorem retained (h : Book I E M B L)
    (a : Sub E G ∨ Sub (Spine I M B L) G)
    (t : ∀ i∈w, Cells.Active I (row I E) i c)
    (p : Sum (row I E) w c n) : ∃ k, Sum (row I G) w c k ∧ k≤n := by
  induction w generalizing n with
  | nil => exact ⟨n,p,Nat.le_refl _⟩
  | cons x w ih =>
    obtain ⟨u,v,⟨l,r⟩,y,rfl⟩ := p
    obtain ⟨k,z,b⟩ := ih (fun i g => t _ (by simp [g])) y
    obtain ⟨j,f⟩ := nearest r
    have g : Route G x c j := by
      rcases a with e|e
      · exact subset f.1 e
      exact subset (direct h ((h.marks _ _ _).mpr ⟨t x (by simp),f⟩)) e
    exact ⟨j+k,⟨_,_,⟨l,g⟩,z,rfl⟩,Nat.add_le_add (f.2 _ r) b⟩

theorem invariant (h : Book I E M B L)
    (a : Sub E G ∨ Sub (Spine I M B L) G) (s : Sub G (union E (Spine I M B L))) :
    Pure I (row I E) (row I G) := by
  intro w o l
  have f : Improves (row I E) (row I G) w := by
    intro d k p
    obtain ⟨c,n,v⟩ := attain p
    have b := v.2 d k p
    obtain ⟨m,t,z⟩ := retained h a (fun i u => ⟨w,o,⟨l,n,v⟩,u⟩) v.1
    exact ⟨c,m,t,by unfold Before at *;omega⟩
  have g : Improves (row I G) (row I E) w := by
    intro d k p
    obtain ⟨m,v,t⟩ := mirror h s p
    exact ⟨_,_,v,by have := Nat.mod_le d B;unfold Before;omega⟩
  exact fun _ _ => ⟨transfer f g,transfer g f⟩

#print axioms invariant
end Rewire
end Envelope

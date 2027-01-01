import RewireSpine
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

theorem edge (h : Book I E M B L)
    (r : union E (Spine I M B L) i j) :
    ∃ d, Route E (i%B) (j%B) d ∧ 1+i/B=d+j/B := by
  rcases r with e|e
  · obtain ⟨a,b⟩ := h.box.2 _ _ e
    rw [Nat.mod_eq_of_lt a,Nat.mod_eq_of_lt b,Nat.div_eq_of_lt a,Nat.div_eq_of_lt b]
    exact ⟨1,.step e (.self _),rfl⟩
  cases e with
  | @next x t p v =>
    have a := h.box.1 _ p
    rw [(slotLaw a t).1,(slotLaw a t).2,(slotLaw a (t+1)).1,(slotLaw a (t+1)).2]
    exact ⟨0,.self _,by omega⟩
  | @exit x t y p =>
    have v := (h.marks _ _ _).mp p
    obtain ⟨_,a,b⟩ := boundedMark h.box v
    rw [(slotLaw a t).1,(slotLaw a t).2,Nat.mod_eq_of_lt b,Nat.div_eq_of_lt b]
    exact ⟨t+1,v.2.1,by omega⟩

theorem project (h : Book I E M B L)
    (r : Route (union E (Spine I M B L)) i j n) :
    ∃ d, Route E (i%B) (j%B) d ∧ n+i/B=d+j/B := by
  induction r with
  | self => exact ⟨0,.self _,rfl⟩
  | step p _ ih =>
    obtain ⟨_,a,b⟩ := edge h p
    obtain ⟨_,v,t⟩ := ih
    exact ⟨_,append a v,by omega⟩

theorem safe (h : Book I E M B L) (s : Sub G (union E (Spine I M B L))) :
    DAG E → DAG G := by
  intro f x n t
  obtain ⟨d,r,q⟩ := project h (subset t s)
  have := f _ _ r
  omega

theorem mirror (h : Book I E M B L) (s : Sub G (union E (Spine I M B L)))
    (v : Sum (row I G) w c n) :
    ∃ k, Sum (row I E) w (c%B) k ∧ k≤n := by
  induction w generalizing n with
  | nil => exact ⟨n,v,Nat.le_refl _⟩
  | cons x w ih =>
    obtain ⟨a,b,⟨p,t⟩,z,rfl⟩ := v
    obtain ⟨k,u,l⟩ := ih z
    obtain ⟨d,r,q⟩ := project h (subset t s)
    rw [Nat.mod_eq_of_lt (h.box.1 _ p)] at r
    rw [Nat.div_eq_of_lt (h.box.1 _ p)] at q
    have := Nat.zero_le (c/B)
    exact ⟨d+k,⟨_,_,⟨p,r⟩,u,rfl⟩,by omega⟩

#print axioms safe
#print axioms mirror
end Rewire
end Envelope

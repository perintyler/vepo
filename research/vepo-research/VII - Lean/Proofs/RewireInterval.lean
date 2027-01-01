import RewireUnion
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}


theorem extendSum (s : Sub E F) (t : Sum (row I E) w c n) :
    Sum (row I F) w c n := by
  induction w generalizing n with
  | nil => exact t
  | cons x w ih =>
    obtain ⟨a,b,⟨p,r⟩,g,rfl⟩ := t
    exact ⟨_,_,⟨p,subset r s⟩,ih g,rfl⟩

theorem between (s : Sub E G) (t : Sub G F) (p : Pure I (row I E) (row I F)) :
    Pure I (row I E) (row I G) := by
  intro w o l c n
  have a : Improves (row I E) (row I G) w :=
    fun _ _ r => ⟨_,_,extendSum s r,by unfold Before;omega⟩
  have b : Improves (row I G) (row I E) w := by
    intro j k r
    obtain ⟨d,m,v⟩ := attain (extendSum t r)
    exact ⟨_,_,((p w o l _ _).mpr v).1,v.2 _ _ (extendSum t r)⟩
  exact ⟨transfer a b,transfer b a⟩

theorem unionPure (o : One E F y) (p : Pure I (row I E) (row I F)) :
    Pure I (row I E) (row I (union E F)) := by
  intro w v l c n
  have a : Improves (row I E) (row I (union E F)) w :=
    fun _ _ r => ⟨_,_,extendSum (fun _ _ g => Or.inl g) r,by unfold Before;omega⟩
  have b : Improves (row I (union E F)) (row I E) w := by
    intro j k r
    rcases unionColumn o j with u|u
    · obtain ⟨d,h,t⟩ := descend u r
      exact ⟨_,_,h,by unfold Before;omega⟩
    obtain ⟨d,h,t⟩ := descend u r
    obtain ⟨z,m,g⟩ := attain h
    have := g.2 _ _ h
    exact ⟨_,_,((p w v l _ _).mpr g).1,by unfold Before at *;omega⟩
  exact ⟨transfer a b,transfer b a⟩

#print axioms unionPure
end Rewire
end Envelope

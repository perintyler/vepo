import IncidenceForm
namespace Envelope
namespace Rewire
namespace Incidence
variable {E F G R : Graph} {n k i j a b x y d c t l m B : Nat} {w : Word}

def Either (n : Nat) (R : Graph) (x y k : Nat) :=
  (x=y ∧ k=0) ∨ (Source n x ∧ y=0 ∧ k=1) ∨
    ∃ i<n, ∃ j<n, x=src i ∧ y=dst n j ∧ R i j ∧ k=2

theorem classify (h : Form n R E) (s : vis n x) (v : vis n y)
    (p : Route E x y k) : Either n R x y k := by
  cases p with
  | self => exact .inl ⟨rfl,rfl⟩
  | @step x z y d e p =>
    obtain ⟨⟨i,l,rfl⟩,g|g⟩ := first h e s
    · subst z
      obtain ⟨rfl,rfl⟩ := sink h (zero n) (noZero n) p
      exact .inr (.inl ⟨⟨i,l,rfl⟩,rfl,rfl⟩)
    cases p with
    | self => exact False.elim (g v)
    | step u r =>
      obtain ⟨j,b,rfl⟩ := second h u g
      obtain ⟨rfl,rfl⟩ := sink h (target b) (noSource b) r
      exact .inr (.inr ⟨i,l,j,b,rfl,rfl,(h.pairs _ l _ b).mpr ⟨_,e,u⟩,rfl⟩)

theorem realize (h : Form n R E) (p : Either n R x y k) : Route E x y k := by
  rcases p with ⟨rfl,rfl⟩|⟨⟨i,v,rfl⟩,rfl,rfl⟩|⟨i,v,j,u,rfl,rfl,t,rfl⟩
  · exact .self _
  · exact .step (h.zero _ v) (.self _)
  obtain ⟨_,a,b⟩ := (h.pairs i v j u).mp t
  exact .step a (.step b (.self _))

theorem improve (h : Form n R E) (g : Form n R F) :
    Improves (row (vis n) E) (row (vis n) F) w := by
  intro c k t
  by_cases v : vis n c
  · refine ⟨c,k,?_,by unfold Before;omega⟩
    induction w generalizing k with
    | nil => exact t
    | cons x w ih =>
      obtain ⟨a,b,⟨s,r⟩,u,rfl⟩ := t
      exact ⟨_,_,⟨s,realize g (classify h s v r)⟩,ih _ u,rfl⟩
  have aux : ∃ d, Sum (row (vis n) F) w 0 d ∧ d≤k := by
    induction w generalizing k with
    | nil => exact ⟨0,rfl,Nat.zero_le _⟩
    | cons x w ih =>
      obtain ⟨a,b,⟨s,r⟩,u,rfl⟩ := t
      obtain ⟨d,q,f⟩ := ih _ u
      cases r with
      | self => exact False.elim (v s)
      | step e _ =>
        obtain ⟨i,p,rfl⟩ := (first h e s).1
        exact ⟨1+d,⟨1,d,⟨s,.step (g.zero i p) (.self _)⟩,q,rfl⟩,by omega⟩
  obtain ⟨_,u,l⟩ := aux
  exact ⟨_,_,u,by unfold Before;omega⟩

theorem pure (h : Form n R E) (g : Form n R F) :
    Pure (vis n) (row (vis n) E) (row (vis n) F) :=
  fun _ _ _ _ _ => ⟨transfer (improve h g) (improve g h),transfer (improve g h) (improve h g)⟩

#print axioms pure
end Incidence
end Rewire
end Envelope

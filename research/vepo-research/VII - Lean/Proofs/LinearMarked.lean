import LinearCopy
namespace Envelope
namespace Rewire
namespace Linear
variable {E F G D : Graph} {I P Q A C : Nat → Prop} {w : Word}
  {x y i j k d n a b c B t : Nat}

structure Match (I : Nat → Prop) (E F : Graph) (B : Nat) : Prop where
  left : Box I E B
  right : Box I F B
  marks : Marks I E=Marks I F

theorem agree (h : Match I E F B) : Pure I (row I E) (row I F) :=
  chainPure ((connected h.left h.right).mpr h.marks)

theorem reverseMatch (h : Match I E F B) : Match I F E B := ⟨h.right,h.left,h.marks.symm⟩

def Hit (I : Nat → Prop) (E : Graph) (t i : Nat) := ∃ d, Marks I E i t d
def Good (I : Nat → Prop) (E : Graph) (t : Nat) (A : Nat → Prop) :=
  ∀ i, A i → Hit I E t i

variable {K : Prop}
def Fast (K : Prop) (E : Graph) (i j n : Nat) :=
  ∃ k, Route E i j k ∧ k≤n ∧ (K → n>0 → k>0)

theorem cross (h : Match I E F B) (dag : K → DAG E)
    (a : Hit I E j i) (p : Fast K E i j n) : Fast K F i j n := by
  obtain ⟨d,m⟩ := a
  have t := m
  rw [h.marks] at t
  obtain ⟨k,r,l,g⟩ := p
  refine ⟨_,t.2.1,Nat.le_trans (m.2.2 _ r) l,?_⟩
  intro u w
  cases d with
  | zero =>
    have b := m.2.1
    cases b
    have := dag u _ _ r
    have := g u w
    omega
  | succ => omega

theorem visibleCross (h : Match I E F B) (dag : K → DAG E)
    (s : I i) (v : I j) (p : Fast K E i j n) : Fast K F i j n := by
  obtain ⟨_,r⟩ := nearest p.choose_spec.1
  exact cross h dag ⟨_,Spares.active r s v⟩ p

theorem compose (a : Fast K E i j n) (b : Fast K E j c d) : Fast K E i c (n+d) := by
  obtain ⟨u,r,l,g⟩ := a
  obtain ⟨v,s,m,h⟩ := b
  exact ⟨_,append r s,by omega,fun t => by have := g t;have := h t;omega⟩

#print axioms cross
#print axioms visibleCross
end Linear
end Rewire
end Envelope

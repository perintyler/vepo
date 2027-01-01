import IncidenceInvariant
namespace Envelope
namespace Rewire
namespace Incidence
variable {E F G R : Graph} {n k i j a b x y d c t l m B : Nat} {w : Word}

def Thin (n : Nat) (R : Graph) :=
  ∀ i<n, ∀ j<n, i≠j → ∀ a<n, ∀ b<n, R i a → R i b → R j a → R j b → a=b

def Rich (n : Nat) (E : Graph) (x : Nat) :=
  ∃ a<n, ∃ b<n, a≠b ∧ E x (dst n a) ∧ E x (dst n b)

def Has (n : Nat) (E : Graph) (i : Nat) :=
  ∃ x, E (src i) x ∧ Rich n E x

theorem unique (r : Thin n R) (h : Equal n R E) (p : i<n) (q : j<n)
    (a : E (src i) x) (b : E (src j) x) (v : Rich n E x) : i=j := by
  obtain ⟨u,l,t,m,e,f,g⟩ := v
  exact Classical.byContradiction fun z => e (r _ p _ q z _ l _ m
    (covered h p l a f).1 (covered h p m a g).1 (covered h q l b f).1 (covered h q m b g).1)

theorem change (h : Equal n R E) (p : i<n) (o : One E F y)
    (w : Has n E i) (z : ¬Has n F i) :
    (vis n y ∧ y=src i) ∨ (¬vis n y ∧ E (src i) y ∧ Rich n E y) := by
  by_cases s : y=src i
  · exact .inl ⟨s.symm ▸ source p,s⟩
  obtain ⟨x,a,b⟩ := w
  have e := (o _ (Ne.symm s) x).mp a
  by_cases c : x=y
  · subst x
    have v := b
    obtain ⟨j,q,_,_,_,t,_⟩ := b
    exact .inr ⟨(covered h p q a t).2,a,v⟩
  obtain ⟨u,l,t,m,f,g,r⟩ := b
  exact False.elim (z ⟨x,e,u,l,t,m,f,(o _ c _).mp g,(o _ c _).mp r⟩)

theorem single (r : Thin n R) (h : Equal n R E) (o : One E F y)
    (p : i<n) (q : j<n) (a : Has n E i) (b : Has n E j)
    (s : ¬Has n F i) (t : ¬Has n F j) : i=j := by
  rcases change h p o a s with ⟨l,e⟩|⟨l,f,g⟩ <;>
    rcases change h q o b t with ⟨m,w⟩|⟨m,u,v⟩
  · exact Nat.add_left_cancel (e.symm.trans w)
  · exact False.elim (m l)
  · exact False.elim (l m)
  exact unique r h p q f u g

#print axioms single
end Incidence
end Rewire
end Envelope

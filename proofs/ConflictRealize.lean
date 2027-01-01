import ConflictOptimum
namespace Envelope
namespace Conflicts
open PairOracle FixedLoss
variable {Q R X I : Type} {m i j k n : Nat} {ps : List Pair} {xs ys : Word}
  {E : Nat → Nat → Prop} {D : Nat → Prop}

def domain (E : Nat → Nat → Prop) (p : Pair) (i : Nat) :=
  E p.1 p.2 ∧ (i=p.1 ∨ i=p.2)

def answer (p : Pair) (i : Nat) := decide (i=p.1)

theorem realize (ir : ∀ i, ¬E i i) (sym : ∀ i j, E i j → E j i) :
    edge (domain E) answer=E := by
  funext i j
  apply propext
  constructor
  · rintro ⟨p,⟨u,v⟩,⟨_,t⟩,z⟩
    have : i≠j := by grind
    have := sym _ _ u
    grind
  intro e
  have z : j≠i := by intro y;subst j;exact ir i e
  exact ⟨(i,j),⟨e,.inl rfl⟩,⟨e,.inr rfl⟩,by simp [answer,z]⟩

theorem arbitrary (ir : ∀ i, ¬E i i) (sym : ∀ i j, E i j → E j i) (m k : Nat) :
    (∃ qs, Works m (Target.observe m) (domain E) answer qs ∧ qs.length≤k) ↔
      Budget m E k := by
  rw [optimum,realize ir sym]

#print axioms arbitrary
end Conflicts
end Envelope

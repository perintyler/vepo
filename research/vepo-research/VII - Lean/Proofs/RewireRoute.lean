import Observer
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}

inductive Route (E : Nat → Nat → Prop) : Nat → Nat → Nat → Prop
  | self (x : Nat) : Route E x x 0
  | step {x y z n : Nat} : E x y → Route E y z n → Route E x z (n+1)

def row (I : Nat → Prop) (E : Nat → Nat → Prop) : Row :=
  fun x c n => I x ∧ Route E x c n

def Near (E : Nat → Nat → Prop) (x c n : Nat) :=
  Route E x c n ∧ ∀ k, Route E x c k → n≤k

def One (E F : Nat → Nat → Prop) (x : Nat) :=
  ∀ y, y≠x → ∀ z, E y z ↔ F y z

def Faster (E F : Nat → Nat → Prop) (x c : Nat) :=
  ∀ n, Route E x c n → ∃ t, Route F x c t ∧ t≤n

theorem units (I : Nat → Prop) (E : Nat → Nat → Prop) : UnitRows I (row I E) := by
  refine ⟨fun i v => ⟨v,.self _⟩,?_⟩
  rintro i j ⟨_,h⟩
  cases h;rfl

theorem compare (E F : Nat → Nat → Prop) (x c : Nat) :
    Faster E F x c ∨ Faster F E x c := by
  by_cases a : Faster E F x c
  · exact .inl a
  right
  intro n r
  apply Classical.byContradiction
  intro h
  apply a
  intro k t
  exact ⟨n,r,Nat.le_of_not_gt (fun e => h ⟨k,t,Nat.le_of_lt e⟩)⟩

theorem lift (o : One E F x) (h : Faster E F x c) (i : Nat) : Faster E F i c := by
  intro k r
  induction r with
  | self => exact ⟨_,.self _,Nat.le_refl _⟩
  | @step i j z n e t ih =>
    by_cases a : i=x
    · exact a ▸ h _ (a ▸ Route.step e t)
    obtain ⟨w,v,u⟩ := ih h
    exact ⟨_,.step ((o i a j).mp e) v,Nat.succ_le_succ u⟩

theorem column (o : One E F x) (c : Nat) :
    (∀ i, Faster E F i c) ∨ (∀ i, Faster F E i c) := by
  rcases compare E F x c with h|h
  · exact .inl (lift o h)
  exact .inr (lift (fun i a j => (o _ a _).symm) h)

#print axioms column
end Rewire
end Envelope

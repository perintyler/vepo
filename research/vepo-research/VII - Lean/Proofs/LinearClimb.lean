import LinearDAG
namespace Envelope
namespace Rewire
namespace Linear
variable {E F G D : Graph} {I P Q A C : Nat → Prop} {w : Word}
  {x y i j k d n a b c B t : Nat}

theorem keepCore (h : Match I E F B) (g : ∀ j<B, P j ∨ Q j) :
    Keeps I E (core I E F B P Q) := by
  intro i j n m
  obtain ⟨v,_,l⟩ := boundedMark h.left m
  rcases g _ l with p|q
  · exact subset (route (d:=B) m.2.1 v p) (fun _ _ e => .inl e)
  rw [h.marks] at m
  exact subset (route (d:=2*B) m.2.1 v q) (fun _ _ e => .inr e)

theorem keepStage (h : Match I E F B) (g : ∀ j<B, P j ∨ Q j ∨ j=t) :
    Keeps I E (stage I E F B P Q t) := by
  intro i j n m
  obtain ⟨v,_,l⟩ := boundedMark h.left m
  rcases g _ l with p|q|rfl
  · exact subset (route (d:=B) m.2.1 v p) (fun _ _ e => .inl (.inl e))
  · rw [h.marks] at m
    exact subset (route (d:=2*B) m.2.1 v q) (fun _ _ e => .inl (.inr e))
  exact subset (route (A:=Hit I E j) (C:=fun y => y=j) (d:=3*B) m.2.1 ⟨_,m⟩ rfl)
    (fun _ _ e => .inr e)

abbrev Path (I : Nat → Prop) (E F : Graph) (B : Nat) :=
  Track I (4*B) (fun J => Both E F → DAG J)

theorem climb (h : Match I E F B) (s : ∀ j, P j → ¬Q j) (g : ∀ j<B, P j ∨ Q j ∨ j=t)
    (a : Sub D (stage I E F B P Q t)) (b : Keeps I E D) :
    Path I E F B D (stage I E F B P Q t) := by
  have safe : Safe I E F D := by
    intro y
    obtain ⟨j,l,u|v⟩ := stageSafe (t:=t) h s y
    · exact ⟨j,l,.inl (fun _ p _ r => u _ p _ (subset r a))⟩
    exact ⟨j,l,.inr (fun _ p _ r => v _ p _ (subset r a))⟩
  have p := preserve (agree h) safe b
  have q := preserve (agree h) (stageSafe h s) (keepStage h g)
  exact sweep a (stageBox h) fun _ w z =>
    ⟨fun d _ _ r => stageDAG h s d _ _ (subset r z),between w z (trans (symm p) q)⟩

#print axioms climb
end Linear
end Rewire
end Envelope

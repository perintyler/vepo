import LinearInternal
namespace Envelope
namespace Rewire
namespace Linear
variable {E F G D : Graph} {I P Q A C : Nat → Prop} {w : Word}
  {x y i j k d n a b c B t : Nat}

theorem backwardWalk (h : Match I E F B)
    (p : Route (outside (stage I E F B P Q t) I) x y n) (a : B≤y) :
    B≤x ∧ Origin E F B x=Origin E F B y ∧
      Route (Origin E F B y) (x%B) (y%B) n := by
  induction p with
  | self => exact ⟨a,rfl,.self _⟩
  | step e _ ih =>
    obtain ⟨l,g,p⟩ := ih a
    obtain ⟨z,u,f⟩ := internal h e l
    rw [g] at f
    exact ⟨z,u.trans g,.step f p⟩

theorem stageDAG (h : Match I E F B) (s : ∀ j, P j → ¬Q j) (d : Both E F) :
    DAG (stage I E F B P Q t) := by
  intro i n r
  rcases splitRoute (I:=I) r with p|⟨x,a,b,v,w,g,rfl⟩
  · cases n with
    | zero => rfl
    | succ n =>
      have l : B≤i := by
        cases p with
        | step e _ =>
          obtain ⟨u,z⟩ := e
          rcases u with (⟨_,_,_,q,_⟩|⟨_,_,_,q,_⟩)|⟨_,_,_,q,_⟩
          · rcases q with f|⟨f,t⟩
            · omega
            exact False.elim (z (f.symm ▸ t))
          · rcases q with f|⟨f,t⟩
            · omega
            exact False.elim (z (f.symm ▸ t))
          rcases q with f|⟨f,t⟩
          · omega
          exact False.elim (z (f.symm ▸ (boundedMark h.left t.choose_spec).1))
      have u := (backwardWalk h p l).2.2
      have v : DAG (Origin E F B i) := by unfold Origin;split;exact d.2;exact d.1
      exact v _ _ u
  obtain ⟨k,u,_,l⟩ := (arrive h s v (append g w)).old (h.left.1 _ v) (.inl v)
  have := d.1 x k u
  have := l d
  omega

#print axioms stageDAG
end Linear
end Rewire
end Envelope

import LinearRoute
namespace Envelope
namespace Rewire
namespace Linear
variable {E F G D : Graph} {I P Q A C : Nat → Prop} {w : Word}
  {x y i j k d n a b c B t : Nat}

theorem stageBox (h : Match I E F B) :
    Box I (stage I E F B P Q t) (4*B) :=
  unionBox (unionBox (layerBox h.left (by omega)) (layerBox h.right (by omega)))
    (layerBox h.left (by omega))

theorem stageSafe (h : Match I E F B) (s : ∀ j, P j → ¬Q j) :
    Safe I E F (stage I E F B P Q t) := by
  intro y
  by_cases a : y<B
  · by_cases q : Q y
    · refine ⟨y,Nat.le_refl _,.inr ?_⟩
      intro i v n r
      obtain ⟨_,p,u,_⟩ := (arrive h s v r).new a (.inr q)
      exact ⟨_,p,u⟩
    refine ⟨y,Nat.le_refl _,.inl ?_⟩
    intro i v n r
    obtain ⟨_,p,u,_⟩ := (arrive h s v r).old a (.inr q)
    exact ⟨_,p,u⟩
  by_cases b : y<2*B
  · refine ⟨y-B,by omega,.inl ?_⟩
    intro i v n r
    obtain ⟨_,p,u,_⟩ := (arrive h s v r).first (y-B) (by omega) (by omega)
    exact ⟨_,p,u⟩
  by_cases c : y<3*B
  · refine ⟨y-2*B,by omega,.inr ?_⟩
    intro i v n r
    obtain ⟨_,p,u,_⟩ := (arrive h s v r).second (y-2*B) (by omega) (by omega)
    exact ⟨_,p,u⟩
  refine ⟨y-3*B,by omega,.inl ?_⟩
  intro i v n r
  have l := inBox (stageBox h) r ((stageBox (P:=P) (Q:=Q) (t:=t) h).1 _ v)
  obtain ⟨_,_,_,_,p,_,g,rfl⟩ := (arrive h s v r).third (y-3*B) (by omega) (by omega)
  obtain ⟨_,d,u,_⟩ := compose p g
  exact ⟨_,d,u⟩

#print axioms stageSafe
end Linear
end Rewire
end Envelope

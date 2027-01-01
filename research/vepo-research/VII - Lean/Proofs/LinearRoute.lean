import LinearStage
namespace Envelope
namespace Rewire
namespace Linear
variable {E F G D : Graph} {I P Q A C : Nat → Prop} {w : Word}
  {x y i j k d n a b c B t : Nat}

theorem advance (h : Match I E F B) (s : ∀ j, P j → ¬Q j) (v : I i)
    (a : Arrive I E F B Q t i x n) (e : stage I E F B P Q t x y) :
    Arrive I E F B Q t i y (n+1) := by
  rcases e with (⟨u,j,r,p,q⟩|⟨u,j,r,p,q⟩)|⟨u,j,r,p,q⟩
  · obtain ⟨l,m⟩ := h.left.2 _ _ r
    have b : Fast (Both E F) E i u n := by
      rcases p with g|⟨rfl,w⟩
      · exact a.first _ l g
      exact a.old l (.inl w)
    have f := compose b (one r)
    rcases q with g|⟨g,w⟩
    · rw [g];exact first m f
    rw [g]
    exact low m (fun _ => f) fun z =>
      visibleCross h (fun d => d.1) v (z.resolve_right (s _ w)) f
  · obtain ⟨l,m⟩ := h.right.2 _ _ r
    have b : Fast (Both E F) F i u n := by
      rcases p with g|⟨rfl,w⟩
      · exact a.second _ l g
      exact a.new l (.inl w)
    have f := compose b (one r)
    rcases q with g|⟨g,w⟩
    · rw [g];exact second m f
    rw [g]
    exact low m (fun z => visibleCross (reverseMatch h) (fun d => d.2) v
      (z.resolve_right (fun k => k w)) f) (fun _ => f)
  obtain ⟨l,m⟩ := h.left.2 _ _ r
  have b : Via I E F t i u n := by
    rcases p with g|⟨g,w⟩
    · exact a.third _ l g
    subst x
    have z : I u := (boundedMark h.left w.choose_spec).1
    exact ⟨u,n,0,w,a.old l (.inl z),a.new l (.inl z),here,rfl⟩
  have f := viaStep b r
  rcases q with g|⟨g,w⟩
  · rw [g];exact third m f
  subst t
  rw [g]
  exact low m (fun _ => (viaEnd h f).1) (fun _ => (viaEnd h f).2)

theorem arrive (h : Match I E F B) (s : ∀ j, P j → ¬Q j) (v : I i)
    (r : Route (stage I E F B P Q t) i y n) : Arrive I E F B Q t i y n := by
  induction n generalizing y with
  | zero => cases r;exact low (h.left.1 _ v) (fun _ => here) (fun _ => here)
  | succ n ih =>
    obtain ⟨_,p,q⟩ := Geometry.Fixed.lastEdge r
    exact advance h s v (ih p) q

#print axioms arrive
end Linear
end Rewire
end Envelope

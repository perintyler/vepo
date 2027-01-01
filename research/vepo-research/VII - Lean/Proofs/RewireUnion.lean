import RewireBound
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}


theorem lastExit (o : One E F y) (p : Route (union E F) i j n) :
    (Route E i j n ∧ Route F i j n) ∨
    ∃ a b, Route (union E F) i y a ∧ (Route E y j (b+1) ∨ Route F y j (b+1)) ∧
      a+(b+1)=n := by
  induction p with
  | self => exact .inl ⟨.self _,.self _⟩
  | @step x z j n e r ih =>
    rcases ih with ⟨u,v⟩|⟨a,b,t,s,h⟩
    · by_cases g : x=y
      · subst x
        refine .inr ⟨0,n,.self _,?_,by omega⟩
        rcases e with e|e
        · exact .inl (.step e u)
        exact .inr (.step e v)
      left
      rcases e with e|e
      · exact ⟨.step e u,.step ((o x g z).mp e) v⟩
      exact ⟨.step ((o x g z).mpr e) u,.step e v⟩
    exact .inr ⟨a+1,b,.step e t,s,by omega⟩

theorem unionLeft (o : One E F y) : One (union E F) E y := by
  intro x h z
  exact ⟨Or.rec id (o x h z).mpr,Or.inl⟩

theorem unionRight (o : One E F y) : One (union E F) F y := by
  intro x h z
  exact ⟨Or.rec (o x h z).mp id,Or.inr⟩

theorem unionColumn (o : One E F y) (j : Nat) :
    (∀ x, Faster (union E F) E x j) ∨ (∀ x, Faster (union E F) F x j) := by
  rcases compare E F y j with l|l
  · right
    apply lift (unionRight o)
    intro n p
    rcases lastExit o p with ⟨_,a⟩|⟨_,b,_,s,e⟩
    · exact ⟨_,a,Nat.le_refl _⟩
    rcases s with t|t
    · obtain ⟨_,r,v⟩ := l _ t
      exact ⟨_,r,by omega⟩
    exact ⟨_,t,by omega⟩
  left
  apply lift (unionLeft o)
  intro n p
  rcases lastExit o p with ⟨a,_⟩|⟨_,b,_,s,e⟩
  · exact ⟨_,a,Nat.le_refl _⟩
  rcases s with t|t
  · exact ⟨_,t,by omega⟩
  obtain ⟨_,r,v⟩ := l _ t
  exact ⟨_,r,by omega⟩

theorem unionDAG (o : One E F y) (s : DAG E) (t : DAG F) : DAG (union E F) := by
  intro i n p
  rcases lastExit o p with ⟨r,_⟩|⟨a,b,g,r,e⟩
  · exact s _ _ r
  rcases r with r|r
  · obtain ⟨k,v,_⟩ := lift (unionLeft o) (fun _ _ => ⟨0,.self y,Nat.zero_le _⟩) i a g
    have := s _ _ (append r v)
    omega
  obtain ⟨k,v,_⟩ := lift (unionRight o) (fun _ _ => ⟨0,.self y,Nat.zero_le _⟩) i a g
  have := t _ _ (append r v)
  omega

#print axioms unionColumn
#print axioms unionDAG
end Rewire
end Envelope

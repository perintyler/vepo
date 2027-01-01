import RewireVisits
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}


theorem through (o : One E F y) (p : Via E i j n y) (q : Near F i j n) :
    ∀ x, Faster F E x j := by
  apply lift (fun _ a _ => (o _ a _).symm)
  obtain ⟨a,b,u,v,e⟩ := p
  have r : Faster E F y y := fun _ _ => ⟨0,.self _,Nat.zero_le _⟩
  obtain ⟨k,g,l⟩ := lift o r i _ u
  intro d t
  have := q.2 _ (append g t)
  exact ⟨_,v,by omega⟩

theorem saturated (o : One E F y) (h : Box I E (n+1)) (g : Box I F (n+1))
    (p : i<n+1) (s : Near E i j n) (t : Near F i j n) : ∀ x, Faster F E x j := by
  by_cases u : y<n+1
  · exact through o (allVia h p s u) t
  have sub : Sub F E := by
    intro x z a
    have := (g.2 _ _ a).1
    exact (o x (by omega) z).mpr a
  exact fun _ k r => ⟨k,subset r sub,Nat.le_refl _⟩

theorem frozen {P : Graph → Prop} (h : Track I (n+1) P E F)
    (m : Marks I E i j n) : ∀ x, Faster F E x j := by
  induction h with
  | stay => exact fun _ k r => ⟨k,r,Nat.le_refl _⟩
  | move a b r t o s =>
    exact saturated o a b (boundedMark a m).2.1 m.2
      (carry (future o (cut a) (cut b) s) m).2
  | join v _ u z =>
    intro x k r
    obtain ⟨d,g,l⟩ := z (carry (forget v) m) x k r
    obtain ⟨b,t,e⟩ := u m x d g
    exact ⟨b,t,by omega⟩

theorem frozenColumn {P : Graph → Prop} (h : Track I (n+1) P E F)
    (m : Marks I E i j n) : Near E x j d ↔ Near F x j d := by
  have aux {A C : Graph} (p : Faster A C x j) (q : Faster C A x j) (r : Near A x j d) :
      Near C x j d := by
    have z (k) (t : Route C x j k) : d≤k := by
      obtain ⟨_,a,b⟩ := q _ t
      exact Nat.le_trans (r.2 _ a) b
    obtain ⟨_,a,b⟩ := p _ r.1
    exact ⟨(Nat.le_antisymm b (z _ a)) ▸ a,z⟩
  have a := frozen h m x
  have b := frozen (reverse h) (carry (forget h) m) x
  exact ⟨aux b a,aux a b⟩

#print axioms through
#print axioms frozenColumn
end Rewire
end Envelope

import ForkEntries
namespace Envelope
namespace ForkClass
open RankedFork AuditWalk KeepTrial
variable {ids w : Word} {es : Edges} {I : Nat → Prop} {H G : Row} {a b x y c d i B k m n : Nat}

theorem wins (r : UnitRows I H) (g : Direct I H i) (l : Limit I H i k)
    (o : Over I w) (p : Mixed w) (t : w.length≤k) : Best H w i w.length := by
  refine ⟨by simpa using flat (fun x v => g.1 x (o x v)),?_⟩
  intro c n s
  by_cases h : I c
  · obtain ⟨x,v,d⟩ := diff p c
    obtain ⟨a,y,b⟩ := entry s v
    have q := l x c (o x v) h d a y
    unfold Before at *
    omega
  obtain ⟨u,b⟩ := ones r o h s
  rcases Nat.eq_or_lt_of_le u with f|f
  · obtain ⟨x,v,y,z,d⟩ := p
    exact .inr ⟨f,g.2 x y (o x v) (o y z) d c h (b f.symm x v) (b f.symm y z)⟩
  exact .inl f

theorem rowUnit : UnitRows I (row I B i) := by
  refine ⟨fun x v => ⟨v,.inl ⟨rfl,rfl⟩⟩,?_⟩
  rintro x y ⟨_,h⟩
  omega

theorem rowDirect (s : i<B) : Direct I (row I B i) i := by
  refine ⟨fun x v => ⟨v,.inr ⟨s,rfl,rfl⟩⟩,?_⟩
  rintro x y _ _ _ c _ ⟨_,p⟩ _
  omega

theorem rowApart (v : ¬I i) : Apart I (row I B i) := by
  rintro x y _ h d ⟨n,_,e|⟨_,rfl,_⟩⟩
  · exact d e.1
  exact v h

theorem unlimited (a : Apart I H) : Limit I H i k :=
  fun x y u v d n h => (a x y u v d ⟨n,h⟩).elim

theorem modelWins (v : ¬I i) (s : i<B) (o : Over I w) (p : Mixed w) :
    Best (row I B i) w i w.length :=
  wins rowUnit (rowDirect s) (unlimited (rowApart v)) o p (Nat.le_refl _)

theorem equalAt (h : Best H w i n) (g : Best G w i n) : Exact H G w := by
  intro c m
  constructor
  · intro p
    obtain ⟨rfl,rfl⟩ := unique p h
    exact g
  intro p
  obtain ⟨rfl,rfl⟩ := unique p g
  exact h

theorem constant (r : UnitRows I H) (o : Over I w) (p : ¬Mixed w) (v : x∈w) :
    Best H w x 0 := by
  have a : ∀ y∈w, H y x 0 := by
    intro y h
    have : y=x := by
      exact Classical.byContradiction fun d => p ⟨y,h,x,v,d⟩
    rw [this]
    exact r.refl x (o x v)
  refine ⟨by simpa using flat a,?_⟩
  intro c n s
  obtain ⟨b,h,u⟩ := entry s v
  by_cases f : b=0
  · subst b
    have := r.zero _ _ h
    unfold Before
    omega
  exact .inl (by omega)

#print axioms wins
#print axioms modelWins
#print axioms constant
end ForkClass
end Envelope

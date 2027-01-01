import ViewIntervalCases
namespace Cache
namespace ViewShared
open ViewInterval ViewLoop ViewIndex ViewReset SingletonTrace Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

variable {X E O U K : Type} {L : List (Event X E) → Prop} {P : Except E X → Prop}
  {g : Label X E O} {h : Label X E U} {f : X → K} {c : Cap K}
  {s t : O} {e : Event K E} {k : K} {r : Except E X}

variable {d : Nat} {q y : List (Event X E)} {x : Event X E}
  {g₀ : View K E → O} {A : List (Event X E) → Prop}
  {u : O → List K} {v : View K E}

variable {ts us : List (List (Event X E))}

variable {m n : Nat} {w : List (Event X E)}
  {G : Nat → View K E → O}

variable {p : View K E → List K} {D : Label X E Nat}

noncomputable abbrev labelAt (L : List (Event X E) → Prop) (f : X → K)
    (w : List (Event X E)) (d : Nat) :=
  revised L f d id (observe f d [] w)

def liftPolicy (d : Nat) (p : View K E → List K) (v : View K E) :=
  p (v.1,v.2.take d)

theorem project (z : d≤n) :
    liftPolicy d p (observe f n q y) = p (observe f d q y) := by
  simp [liftPolicy,observe,List.take_take,Nat.min_eq_left z]

theorem smaller (z : d≤n) (r : known L f n (observe f n q y)) :
    known L f d (observe f d q y) := by
  obtain ⟨a,b,m,e⟩ := r
  refine ⟨a,b,m,?_⟩
  simpa [observe,List.take_take,Nat.min_eq_left z] using
    congrArg (fun v : View K E => (v.1,v.2.take d)) e

theorem same (z : d≤n) (r : known L f n (observe f n q y)) :
    liftPolicy d p (labelAt L f w n q y)=p (labelAt L f w d q y) := by
  unfold labelAt revised old
  rw [used r,used (smaller z r)]
  exact project z

theorem carry (a : L w) (z : d≤n) (h : Follows (union L A) (labelAt L f w d) f c p)
    (b : Supported L (union L A) f n) :
    Follows (union L A) (labelAt L f w n) f c (liftPolicy d p) := by
  have r := ViewReset.restrict (L:=L) (fun _ m => .inl m) h
  apply ViewReset.extend ⟨w,a,rfl⟩
  · simp only [Follows,old,id_eq,project z]
    exact r
  intro q x y t
  cases v : x.2
  · obtain ⟨x,k⟩ := x
    change k=false at v
    subst k
    cases x <;> trivial
  change Hit (liftPolicy d p (labelAt L f w n q (x::y))) _
  rw [same (w:=w) z (b q x y t v)]
  exact (h.2.2 _ _ _ t).1

theorem least {P : Nat → Prop} (a : ∃ i, P i) : ∃ d, P d ∧ ∀ n, P n → d≤n := by
  obtain ⟨i,h⟩ := a
  induction i using Nat.strongRecOn with
  | ind i ih =>
    by_cases b : ∃ j, j<i ∧ P j
    · obtain ⟨j,r,s⟩ := b
      exact ih j r s
    exact ⟨i,h,fun j z => Nat.le_of_not_lt fun r => b ⟨j,r,z⟩⟩

theorem common (a : L w) :
    ∃ u, ∀ d, Can L A f (fun _ => id) w c d ↔ Follows (union L A) (labelAt L f w d) f c u := by
  by_cases b : ∃ d, Can L A f (fun _ => id) w c d
  · obtain ⟨i,⟨p,r⟩,l⟩ := least b
    exact ⟨liftPolicy i p,fun d =>
      ⟨fun h => carry a (l _ h) r (ViewInterval.necessary a h).2,fun v => ⟨_,v⟩⟩⟩
  exact ⟨fun _ => [],fun d => ⟨fun h => (b ⟨d,h⟩).elim,fun v => ⟨_,v⟩⟩⟩

#print axioms least
#print axioms common
#print axioms project
#print axioms smaller
#print axioms same
#print axioms carry
end ViewShared
end Cache

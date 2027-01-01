import ViewSharedCases
namespace Cache
namespace ViewFirst
open ViewShared ViewInterval ViewLoop ViewIndex ViewReset SingletonTrace Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

variable {X E O U K : Type} {L : List (Event X E) → Prop} {P : Except E X → Prop}
  {g : Label X E O} {h : Label X E U} {f : X → K} {c : Cap K}
  {s t : O} {e : Event K E} {k : K} {r : Except E X}

variable {d : Nat} {q y : List (Event X E)} {x : Event X E}
  {g₀ : View K E → O} {A : List (Event X E) → Prop}
  {u : O → List K} {v : View K E}

variable {ts us : List (List (Event X E))}

variable {m n : Nat} {w : List (Event X E)}
  {G : Nat → View K E → O}

variable {p : View K E → List K}

theorem reveal (h : Follows L (observe f d) f c p)
    (r : known L f (d+1) (observe f (d+1) q (x::y))) :
    Hit (p (labelAt L f w d q (x::y))) (encode f x) := by
  unfold labelAt revised old
  rw [used (smaller (Nat.le_succ d) r)]
  obtain ⟨b,t,m,e⟩ := r
  have v := congrArg Prod.snd e
  cases t with
  | nil => simp [observe] at v
  | cons z t =>
    have u := (List.cons.inj v).1
    have j : observe f d b (z::t)=observe f d q (x::y) := by
      simpa only [observe,List.take_take,Nat.min_eq_left (Nat.le_succ d)] using
        congrArg (fun v : View K E => (v.1,v.2.take d)) e
    rw [← j,← u]
    exact (h.2.2 _ _ _ m).1

theorem earlier (a : L w) (h : Follows L (observe f d) f c p) (z : d<n)
    (v : Can L A f (fun _ => id) w c n) :
    Follows (union L A) (labelAt L f w d) f c p := by
  have j := down (Nat.succ_le_of_lt z) (ViewInterval.necessary a v).2
  apply ViewReset.extend (f:=f) (d:=d) (g₀:=id) (s:=observe f d [] w) ⟨w,a,rfl⟩ h
  intro q x y m
  cases b : x.2
  · obtain ⟨x,k⟩ := x
    change k=false at b
    subst k
    cases x <;> trivial
  exact reveal h (j q x y m b)

def First (L : List (Event X E) → Prop) (f : X → K) (c : Cap K) (d : Nat) :=
  Base L f (fun _ => id) c d ∧ ∀ n, Base L f (fun _ => id) c n → d≤n

theorem firstLaw (a : L w) (h : First L f c d) :
    (∃ n, Can L A f (fun _ => id) w c n) ↔ Can L A f (fun _ => id) w c d := by
  refine ⟨?_,fun p => ⟨_,p⟩⟩
  rintro ⟨n,v⟩
  rcases Nat.eq_or_lt_of_le (h.2 _ (ViewInterval.necessary a v).1) with rfl|z
  · exact v
  obtain ⟨p,r⟩ := h.1
  exact ⟨p,earlier a r z v⟩

theorem choose (a : L w) :
    ∃ d, ∀ A, (∃ n, Can L A f (fun _ => id) w c n) ↔ Can L A f (fun _ => id) w c d := by
  by_cases b : ∃ n, Base L f (fun _ => id) c n
  · obtain ⟨d,h⟩ := ViewShared.least b
    exact ⟨d,fun _ => firstLaw a h⟩
  exact ⟨0,fun _ => ⟨fun ⟨_,h⟩ => (b ⟨_,(ViewInterval.necessary a h).1⟩).elim,
    fun h => ⟨_,h⟩⟩⟩

#print axioms reveal
#print axioms earlier
#print axioms firstLaw
#print axioms choose
end ViewFirst
end Cache

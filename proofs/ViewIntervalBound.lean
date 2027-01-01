import ViewIntervalLaw
namespace Cache
namespace ViewInterval
open ViewLoop ViewIndex ViewReset SingletonTrace Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

variable {X E O U K : Type} {L : List (Event X E) → Prop} {P : Except E X → Prop}
  {g : Label X E O} {h : Label X E U} {f : X → K} {c : Cap K}
  {s t : O} {e : Event K E} {k : K} {r : Except E X}

variable {d : Nat} {q y : List (Event X E)} {x : Event X E}
  {g₀ : View K E → O} {A : List (Event X E) → Prop}
  {u : O → List K} {v : View K E}

variable {ts us : List (List (Event X E))}

variable {m n : Nat} {w : List (Event X E)}
  {G : Nat → View K E → O}

def Bounded (L : List (Event X E) → Prop) (m : Nat) := ∀ t, L t → t.length≤m

theorem oldCut (b : Bounded L m) (z : m≤n) (a : L (q++y)) :
    observe f n q y=observe f m q y := by
  have r := b _ a
  rw [List.length_append] at r
  have h : (y.map (Cache.encode f)).length≤m := by simp;omega
  simp [observe,List.take_of_length_le h,List.take_of_length_le (Nat.le_trans h z)]

theorem later (p : Can L A f G w c d) (r : union L A (q++x::y)) (h : x.2=true) :
    0<q.length := by
  cases q with
  | cons => simp
  | nil =>
    obtain ⟨u,t⟩ := p
    have v := (t.2.2 [] x y r).1
    rw [t.1 (x::y) r] at v
    obtain ⟨e,k⟩ := x
    change k=true at h
    subst k
    cases e <;> cases v

theorem full (b : Bounded L m) (z : 0<q.length)
    (p : known L f m (observe f m q y)) : known L f n (observe f n q y) := by
  obtain ⟨r,t,a,e⟩ := p
  have l := b _ a
  rw [List.length_append] at l
  have u := congrArg (fun s => s.1.length) e
  have v := congrArg (fun s => s.2.length) e
  simp only [observe,List.length_map,List.length_take] at u v
  have ht : (t.map (Cache.encode f)).length≤m := by rw [List.length_map];omega
  have hy : (y.map (Cache.encode f)).length≤m := by rw [List.length_map];omega
  simp only [observe,Prod.mk.injEq,List.take_of_length_le ht,List.take_of_length_le hy] at e
  exact ⟨r,t,a,Prod.ext e.1 (congrArg (List.take n) e.2)⟩

theorem allSupported (a : L w) (b : Bounded L m) (p : Can L A f G w c m) :
    Supported L (union L A) f n :=
  fun q x t r h => full b (later p r h) ((necessary a p).2 q x t r h)

theorem stabilize (a : L w) (b : Bounded L m) (z : m≤n) :
    Can L A f (fun _ => id) w c n ↔ Can L A f (fun _ => id) w c m := by
  constructor
  · intro h
    have k := necessary a h
    have v : Base L f (fun _ => id) c m :=
      refinement id (fun q t p => (oldCut (f:=f) b z p).symm) c k.1
    have j := down z k.2
    cases m with
    | succ => exact (positive a).mpr ⟨v,j⟩
    | zero =>
      obtain ⟨u,o⟩ := v
      refine ⟨u,(bypass (fun _ p => .inl p) ⟨w,a,rfl⟩ ?_).mpr o⟩
      intro q x t r y
      have c1 := later h r y
      obtain ⟨p,s,i,e⟩ := j q x t r y
      have c2 := b _ i
      have c3 := congrArg (fun s => s.1.length) e
      simp only [observe,List.length_map] at c3
      rw [List.length_append] at c2
      omega
  intro h
  cases n with
  | zero =>
    obtain rfl : m=0 := Nat.eq_zero_of_le_zero z
    exact h
  | succ => exact (positive a).mpr ⟨up z (necessary a h).1,allSupported a b h⟩

#print axioms oldCut
#print axioms later
#print axioms full
#print axioms allSupported
#print axioms stabilize
end ViewInterval
end Cache

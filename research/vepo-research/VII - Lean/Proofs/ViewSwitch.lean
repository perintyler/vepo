import ViewSharedDepth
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

noncomputable def mixed (L : List (Event X E) → Prop) (f : X → K)
    (w : List (Event X E)) (D : Label X E Nat) : Label X E (View K E) :=
  fun q y => labelAt L f w (D q y) q y

def SeenAt (L : List (Event X E) → Prop) (f : X → K) (D : Label X E Nat)
    (q y : List (Event X E)) :=
  known L f (D q y) (observe f (D q y) q y)

def Above (B : List (Event X E) → Prop) (D : Label X E Nat) (d : Nat) :=
  ∀ q y, B (q++y) → d≤D q y

def Marked (L B : List (Event X E) → Prop) (f : X → K) (D : Label X E Nat) :=
  ∀ q x y, B (q++x::y) → x.2=true → SeenAt L f D q (x::y)

def Returns (L B : List (Event X E) → Prop) (f : X → K) (w : List (Event X E))
    (D : Label X E Nat) (d : Nat) (p : View K E → List K) :=
  ∀ q x y, B (q++x::y) → ¬SeenAt L f D q (x::y) → SeenAt L f D (q++[x]) y →
    Allowed [] (encode f x) (p (labelAt L f w d (q++[x]) y))

theorem drop (a : L w) (h : Follows (union L A) (labelAt L f w d) f c p)
    (z : d≤D q y) (r : ¬SeenAt L f D q y) :
    liftPolicy d p (mixed L f w D q y)=[] := by
  unfold mixed labelAt revised old
  rw [unseen r]
  simp only [project z]
  exact (ViewReset.restrict (L:=L) (fun _ m => .inl m) h).1 _ a

theorem keep (z : d≤D q y) (r : SeenAt L f D q y) :
    liftPolicy d p (mixed L f w D q y)=p (labelAt L f w d q y) :=
  same z r

theorem exactSwitch (a : L w) (h : Follows (union L A) (labelAt L f w d) f c p)
    (z : Above (union L A) D d) :
    Follows (union L A) (mixed L f w D) f c (liftPolicy d p) ↔
    Marked L (union L A) f D ∧ Returns L (union L A) f w D d p := by
  constructor
  · intro u
    constructor
    · intro q x y m r
      apply Classical.byContradiction
      intro b
      have j := (u.2.2 _ _ _ m).1
      rw [drop a h (z _ _ m) b] at j
      obtain ⟨e,k⟩ := x
      change k=true at r
      subst k
      cases e <;> cases j
    intro q x y m r b
    have j := (u.2.2 _ _ _ m).2
    rw [drop a h (z _ _ m) r,keep (z (q++[x]) y (by simpa)) b] at j
    exact j
  rintro ⟨v,r⟩
  refine ⟨?_,?_,?_⟩
  · intro t m
    by_cases b : SeenAt L f D [] t
    · rw [keep (z [] t m) b]
      exact h.1 _ m
    exact drop a h (z [] t m) b
  · intro q y m
    by_cases b : SeenAt L f D q y
    · rw [keep (z _ _ m) b]
      exact h.2.1 _ _ m
    rw [drop a h (z _ _ m) b]
    simp [Fits]
  intro q x y m
  have s := z _ _ m
  have t := z (q++[x]) y (by simpa)
  constructor
  · cases b : x.2
    · obtain ⟨e,k⟩ := x
      change k=false at b
      subst k
      cases e <;> trivial
    rw [keep s (v q x y m b)]
    exact (h.2.2 _ _ _ m).1
  by_cases b : SeenAt L f D (q++[x]) y
  · rw [keep t b]
    by_cases e : SeenAt L f D q (x::y)
    · rw [keep s e]
      exact (h.2.2 _ _ _ m).2
    rw [drop a h s e]
    exact r _ _ _ m e b
  rw [drop a h t b]
  simp [Allowed]

#print axioms drop
#print axioms keep
#print axioms exactSwitch
end ViewShared
end Cache

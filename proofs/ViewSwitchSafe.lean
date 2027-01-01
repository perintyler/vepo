import ViewSwitch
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

def Pace (B : List (Event X E) → Prop) (D : Label X E Nat) :=
  ∀ q x y, B (q++x::y) → D q (x::y) ≤ D (q++[x]) y+1

theorem backOne (r : known L f n (observe f n (q++[x]) y)) :
    known L f (n+1) (observe f (n+1) q (x::y)) := by
  obtain ⟨b,z,t,a,h,j,k⟩ := prev r
  have u := congrArg Prod.fst h
  have v := congrArg Prod.snd k
  simp only [observe] at u v
  exact ⟨b,z::t,a,Prod.ext u (by simp [observe,j,v])⟩

theorem paced (a : L w) (h : Follows (union L A) (labelAt L f w d) f c p)
    (z : Above (union L A) D d) (b : Pace (union L A) D) :
    Follows (union L A) (mixed L f w D) f c (liftPolicy d p) ↔
    Marked L (union L A) f D := by
  rw [exactSwitch a h z]
  refine and_iff_left ?_
  intro q x y m u v
  exact (u (smaller (b _ _ _ m) (backOne v))).elim

def Good (L A : List (Event X E) → Prop) (f : X → K) (w : List (Event X E))
    (c : Cap K) (D : Label X E Nat) :=
  ∀ q y, union L A (q++y) → Can L A f (fun _ => id) w c (D q y)

theorem adaptive (a : L w) :
    ∃ u, ∀ D, Good L A f w c D → Pace (union L A) D →
      Follows (union L A) (mixed L f w D) f c u := by
  by_cases b : ∃ d, Can L A f (fun _ => id) w c d
  · obtain ⟨i,⟨p,r⟩,l⟩ := least b
    refine ⟨liftPolicy i p,?_⟩
    intro D h t
    apply (paced a (d:=i) (p:=p) r (fun q y m => l _ (h q y m)) t).mpr
    exact fun q x y m => (ViewInterval.necessary a (h q (x::y) m)).2 q x y m
  exact ⟨fun _ => [],fun D h _ => (b ⟨_,h [] w (.inl a)⟩).elim⟩

#print axioms backOne
#print axioms paced
#print axioms adaptive
end ViewShared
end Cache

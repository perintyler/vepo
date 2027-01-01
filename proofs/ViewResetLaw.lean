import ViewResetStep
namespace Cache
namespace ViewReset
open SingletonTrace Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

variable {X E O U K : Type} {L : List (Event X E) → Prop} {P : Except E X → Prop}
  {g : Label X E O} {h : Label X E U} {f : X → K} {c : Cap K}
  {s t : O} {e : Event K E} {k : K} {r : Except E X}

variable {d : Nat} {q y : List (Event X E)} {x : Event X E}
  {g₀ : View K E → O} {A : List (Event X E) → Prop}
  {u : O → List K} {v : View K E}

def Enlarge (L A : List (Event X E) → Prop) := ∀ t, L t → A t

theorem restrict (a : Enlarge L A) (p : Follows A (revised L f d g₀ s) f c u) :
    Follows L (old f d g₀) f c u := by
  refine ⟨fun t m => ?_,fun q t m => ?_,fun q x t m => ?_⟩
  · rw [← original (s:=s) (q:=[]) (y:=t) m]
    exact p.1 t (a _ m)
  · rw [← original (s:=s) m]
    exact p.2.1 q t (a _ m)
  rw [← original (s:=s) m,← original (s:=s) (q:=q++[x]) (y:=t) (by simpa using m)]
  exact p.2.2 _ _ _ (a _ m)

theorem mustKnow (a : Enlarge L A) (z : Init L (old f d g₀) s)
    (p : Follows A (revised L f d g₀ s) f c u) : Supported L A f d := by
  intro q x t m h
  apply Classical.byContradiction
  intro b
  have r := (p.2.2 q x t m).1
  unfold revised old at r
  rw [unseen b,empty z (restrict a p)] at r
  obtain ⟨x,v⟩ := x
  change v=true at h
  subst v
  cases x <;> cases r

theorem extend (z : Init L (old f d g₀) s) (p : Follows L (old f d g₀) f c u)
    (h : ∀ q x t, A (q++x::t) → Hit (u (revised L f d g₀ s q (x::t))) (encode f x)) :
    Follows A (revised L f d g₀ s) f c u := by
  refine ⟨fun y _ => beginEmpty z p y,?_,fun q x t m => ⟨h _ _ _ m,allowed z p⟩⟩
  intro q y _
  obtain ⟨r,t,m,e⟩ := range z (observe f d q y)
  unfold revised old
  rw [← e]
  exact p.2.1 _ _ m

theorem law (a : Enlarge L A) (z : Init L (old f (d+1) g₀) s) :
    Follows A (revised L f (d+1) g₀ s) f c u ↔
      Follows L (old f (d+1) g₀) f c u ∧ Supported L A f (d+1) :=
  ⟨fun p => ⟨restrict a p,mustKnow a z p⟩,
    fun ⟨p,h⟩ => extend z p (fun _ _ _ m => hit d p (h _ _ _ m))⟩

theorem bypass (a : Enlarge L A) (z : Init L (old f d g₀) s)
    (h : ∀ q x t, A (q++x::t) → x.2=true → L (q++x::t)) :
    Follows A (revised L f d g₀ s) f c u ↔ Follows L (old f d g₀) f c u := by
  refine ⟨restrict a,fun p => extend z p ?_⟩
  intro q x y m
  cases e : x.2
  · obtain ⟨x,v⟩ := x
    change v=false at e
    subst v
    cases x <;> exact True.intro
  have r := h _ _ _ m e
  unfold revised
  rw [original r]
  exact (p.2.2 _ _ _ r).1

#print axioms restrict
#print axioms mustKnow
#print axioms extend
#print axioms law
#print axioms bypass
end ViewReset
end Cache

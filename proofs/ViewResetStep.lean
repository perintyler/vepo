import ViewResetPrev
namespace Cache
namespace ViewReset
open SingletonTrace Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

variable {X E O U K : Type} {L : List (Event X E) → Prop} {P : Except E X → Prop}
  {g : Label X E O} {h : Label X E U} {f : X → K} {c : Cap K}
  {s t : O} {e : Event K E} {k : K} {r : Except E X}

variable {d : Nat} {q y : List (Event X E)} {x : Event X E}
  {g₀ : View K E → O} {A : List (Event X E) → Prop}
  {u : O → List K} {v : View K E}

noncomputable abbrev revised (L : List (Event X E) → Prop) (f : X → K) (d : Nat)
    (g₀ : View K E → O) (s : O) := old f d (reset L f d g₀ s)

def Supported (L A : List (Event X E) → Prop) (f : X → K) (d : Nat) :=
  ∀ q x y, A (q++x::y) → x.2=true → known L f d (observe f d q (x::y))

theorem empty (a : Init L (old f d g₀) s) (b : Follows L (old f d g₀) f c u) :
    u s=[] := by
  obtain ⟨t,m,rfl⟩ := a
  exact b.1 _ m

theorem beginEmpty (a : Init L (old f d g₀) s) (b : Follows L (old f d g₀) f c u)
    (y : List (Event X E)) : u (revised L f d g₀ s [] y)=[] := by
  unfold revised old
  by_cases p : known L f d (observe f d [] y)
  · rw [used p]
    exact empty (start p) b
  rw [unseen p]
  exact empty a b

theorem allowed (a : Init L (old f d g₀) s) (b : Follows L (old f d g₀) f c u) :
    Allowed (u (revised L f d g₀ s q (x::y))) (encode f x)
      (u (revised L f d g₀ s (q++[x]) y)) := by
  unfold revised old
  by_cases p : known L f d (observe f d (q++[x]) y)
  · obtain ⟨w,z,t,m,h,r,v⟩ := prev p
    have r₀ : known L f d (observe f d q (x::y)) := ⟨w,_,m,h⟩
    rw [used p,used r₀,← h,← r,← v]
    exact (b.2.2 _ _ _ m).2
  rw [unseen p,empty a b]
  simp [Allowed]

theorem hit (d : Nat) (b : Follows L (old f (d+1) g₀) f c u)
    (p : x.2=true → known L f (d+1) (observe f (d+1) q (x::y))) :
    Hit (u (revised L f (d+1) g₀ s q (x::y))) (encode f x) := by
  by_cases v : x.2=true
  · obtain ⟨w,t,m,e⟩ := p v
    have h := congrArg Prod.snd e
    cases t with
    | nil => simp [observe] at h
    | cons z t =>
      have j : encode f z=encode f x := (List.cons.inj h).1
      unfold revised old
      rw [used (p v),← e,← j]
      exact (b.2.2 _ _ _ m).1
  obtain ⟨x,vx⟩ := x
  cases x <;> cases vx <;> simp_all [encode,Hit]

#print axioms empty
#print axioms beginEmpty
#print axioms allowed
#print axioms hit
end ViewReset
end Cache

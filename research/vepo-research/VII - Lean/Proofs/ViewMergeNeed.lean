import ViewMergePolicy
namespace Cache
namespace ViewMerge
open ViewBundle ViewSplit ViewRefine Recode ViewCore ViewBatch ViewFirst ViewShared ViewInterval ViewLoop ViewIndex ViewReset SingletonTrace Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

variable {X E O U K : Type} {L : List (Event X E) → Prop} {P : Except E X → Prop}
  {g : Label X E O} {h : Label X E U} {f : X → K} {c : Cap K}
  {s t : O} {e : Event K E} {k : K} {r : Except E X}

variable {d : Nat} {q y : List (Event X E)} {x : Event X E}
  {g₀ : View K E → O} {A : List (Event X E) → Prop}
  {u : O → List K} {v : View K E}

variable {ts us : List (List (Event X E))}

variable {m n : Nat} {w : List (Event X E)}
  {G : Nat → View K E → O}

variable {J : Type} {fine : X → J} {cap : Cap J} {proj : J → K}
  {projector : View J E → View K E}

variable {T : X → Prop} {l : List X}

variable {i j a b : X}

theorem base (e : f i≠f j) (h : ∀ a∈l, Fits c [f a]) :
    Follows (paths E i j l) (observe f 0) f c (select f i j l) := by
  refine ⟨fun _ _ => by simp [select,retain,observe,Residence.used,pack],fun _ _ _ => ViewMerge.fits e h _,?_⟩
  intro q x y m
  constructor
  · have u := quiet _ m x (by simp)
    obtain ⟨r,b⟩ := x
    change b=false at u
    subst b
    cases r <;> trivial
  simp only [observe,List.map_append,List.map_singleton]
  exact step _ _ _ _

theorem loadOne (e : f i≠f j) (h : ∀ a∈l, Fits c [f a]) :
    Can (paths E i j l) (probes (paths E i j l) (asks E i j l))
      f (fun _ => id) (train E i j l i) c 0 := by
  have p : paths E i j l (train E i j l i) := ⟨i,rfl⟩
  refine ⟨_,ViewReset.extend (g₀:=id) (s:=observe f 0 [] (train E i j l i))
    ⟨_,p,rfl⟩ (base e h) ?_⟩
  intro q x y m
  cases b : x.2
  · obtain ⟨r,t⟩ := x
    change t=false at b
    subst t
    cases r <;> trivial
  obtain ⟨a,z,⟨t,rfl⟩,rfl,rfl⟩ := source quiet m b
  change f z ∈ select f i j l
    (labelAt (paths E i j l) f (train E i j l i) 0 (train E i j l z) [ask E z])
  rw [readAt a]
  exact value t

def AllTargets (T : X → Prop) (f : X → K) (c : Cap K) (fine : X → J) (cap : Cap J) :=
  ∀ l : List X, (∀ x∈l, T x ∧ Fits c [f x]) → Fits cap (pack fine l)

theorem together (e : f i≠f j) (z : fine i=fine j)
    (p : PreservesAt E T f c fine cap 0) : AllTargets T f c fine cap := by
  intro l t
  have a : paths E i j l (train E i j l i) := ⟨i,rfl⟩
  have b := restrictTargets (L:=paths E i j l) quiet (R:=asks E i j l)
    (fun _ x h => (t x h.1).1)
  have u := p _ _ _ a b (loadOne e (fun k m => (t k m).2))
  obtain ⟨v,g,r⟩ := ViewBundle.common quiet a u
  apply shrink g (distinct ..)
  intro k h
  obtain ⟨x,m,rfl⟩ := Cache.mem.mp h
  exact r _ x ⟨x,rfl⟩ ⟨m,rfl⟩ (hide z)

#print axioms base
#print axioms loadOne
#print axioms together
end ViewMerge
end Cache

import SingletonTraceEdge
namespace Cache
namespace SingletonTrace
open Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

variable {X E O U K : Type} {L : List (Event X E) → Prop} {P : Except E X → Prop}
  {g : Label X E O} {h : Label X E U} {f : X → K} {c : Cap K}
  {s t : O} {e : Event K E} {k : K} {r : Except E X}

theorem keeps (a : Forced (Edges L g f) s k) : Forced (Edges (plus L P) g f) s k := by
  induction a with
  | hit m => exact .hit (edge.mpr (.inl m))
  | back m d _ ih => exact .back (edge.mpr (.inl m)) d ih

theorem fixed (a : Guard L P g f) :
    Forced (Edges (plus L P) g f) s k ↔ Forced (Edges L g f) s k := by
  refine ⟨?_,keeps⟩
  intro b
  induction b with
  | hit m =>
    rcases edge.mp m with o|⟨r,_,_,e,_⟩
    · exact .hit o
    have p := nonHit f r
    rw [e] at p
    cases p
  | back m d _ ih =>
    rcases edge.mp m with o|⟨r,p,rfl,rfl,rfl⟩
    · exact .back o d ih
    exact False.elim (d ((a r p).2 _ ih))

theorem guardNeeded (a : Cold (Edges (plus L P) g f) (Init (plus L P) g)) :
    Guard L P g f := by
  intro r m
  have z := a (before g r) (init.mpr (.inr ⟨r,m,rfl⟩))
  refine ⟨fun k h => z k (keeps h),?_⟩
  intro k h
  apply Classical.byContradiction
  intro d
  exact z k (.back (edge.mpr (.inr ⟨r,m,rfl,rfl,rfl⟩)) d (keeps h))

theorem coldLaw : Cold (Edges (plus L P) g f) (Init (plus L P) g) ↔
    Cold (Edges L g f) (Init L g) ∧ Guard L P g f := by
  constructor
  · exact fun h => ⟨fun s m k b => h _ (init.mpr (.inl m)) k (keeps b),guardNeeded h⟩
  rintro ⟨a,b⟩ s m k r
  have v := (fixed b).mp r
  rcases init.mp m with h|⟨y,p,rfl⟩
  · exact a _ h _ v
  exact (b _ p).1 _ v

#print axioms keeps
#print axioms fixed
#print axioms guardNeeded
#print axioms coldLaw
end SingletonTrace
end Cache

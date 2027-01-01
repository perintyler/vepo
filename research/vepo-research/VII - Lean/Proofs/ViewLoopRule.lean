import ViewLoopGraph
namespace Cache
namespace ViewLoop
open ViewIndex ViewReset SingletonTrace Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

variable {X E O U K : Type} {L : List (Event X E) → Prop} {P : Except E X → Prop}
  {g : Label X E O} {h : Label X E U} {f : X → K} {c : Cap K}
  {s t : O} {e : Event K E} {k : K} {r : Except E X}

variable {d : Nat} {q y : List (Event X E)} {x : Event X E}
  {g₀ : View K E → O} {A : List (Event X E) → Prop}
  {u : O → List K} {v : View K E}

variable {ts us : List (List (Event X E))}

variable {R T : Moves O K E} {a : Arc O K E}
  {arcs : List (Arc O K E)}

theorem equivalence :
    Implements (Edges L g f) (Init L g) c u ↔
    Follows L g f c u ∧ ∀ s, Fits c (u s) := by
  constructor
  · rintro ⟨z,p,h⟩
    exact ⟨⟨fun t m => z _ ⟨t,m,rfl⟩,fun _ _ _ => p _,
      fun q x t m => h _ _ _ ⟨q,x,t,m,rfl,rfl,rfl⟩⟩,p⟩
  rintro ⟨⟨z,_,h⟩,p⟩
  refine ⟨?_,p,?_⟩
  · rintro _ ⟨t,m,rfl⟩
    exact z _ m
  rintro _ _ _ ⟨q,x,t,m,rfl,rfl,rfl⟩
  exact h q x t m

def union (L A : List (Event X E) → Prop) := fun t => L t ∨ A t

theorem rule (z : Init L (old f d g₀) s) :
    Follows (union L A) (revised L f d g₀ s) f c u ↔
    Follows L (old f d g₀) f c u ∧
    ∀ r e t, Edges A (revised L f d g₀ s) f r e t → Hit (u r) e := by
  constructor
  · intro p
    refine ⟨ViewReset.restrict (fun _ m => .inl m) p,?_⟩
    rintro _ _ _ ⟨q,x,t,m,rfl,rfl,rfl⟩
    exact (p.2.2 _ _ _ (.inr m)).1
  rintro ⟨a,b⟩
  apply ViewReset.extend z a
  rintro q x y (m|m)
  · unfold revised
    rw [original m]
    exact (a.2.2 _ _ _ m).1
  exact b _ _ _ ⟨q,x,y,m,rfl,rfl,rfl⟩

theorem exactRule (z : Init L (old f d g₀) s) :
    Implements (overlay (Edges L (old f d g₀) f) (Edges A (revised L f d g₀ s) f))
      (Init L (old f d g₀)) c u ↔
    Implements (Edges (union L A) (revised L f d g₀ s) f)
      (Init (union L A) (revised L f d g₀ s)) c u := by
  rw [policy,equivalence,equivalence,rule z]
  grind

#print axioms equivalence
#print axioms rule
#print axioms exactRule
end ViewLoop
end Cache

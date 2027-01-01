import ViewLoopCases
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

def Base (L : List (Event X E) → Prop) (f : X → K) (G : Nat → View K E → O)
    (c : Cap K) (d : Nat) := ∃ u, Follows L (old f d (G d)) f c u

def Can (L A : List (Event X E) → Prop) (f : X → K) (G : Nat → View K E → O)
    (w : List (Event X E)) (c : Cap K) (d : Nat) :=
  ∃ u, Follows (union L A) (revised L f d (G d) (old f d (G d) [] w)) f c u

theorem down (z : d≤n) (h : Supported L A f n) : Supported L A f d := by
  intro q x t m b
  obtain ⟨r,y,k,e⟩ := h q x t m b
  refine ⟨r,y,k,?_⟩
  simpa [observe,List.take_take,Nat.min_eq_left z] using
    congrArg (fun p : View K E => (p.1,p.2.take d)) e

theorem necessary (a : L w) (p : Can L A f G w c d) :
    Base L f G c d ∧ Supported L (union L A) f d := by
  obtain ⟨u,b⟩ := p
  exact ⟨⟨u,ViewReset.restrict (fun _ h => .inl h) b⟩,
    mustKnow (fun _ h => .inl h) ⟨w,a,rfl⟩ b⟩

theorem positive (a : L w) :
    Can L A f G w c (d+1) ↔ Base L f G c (d+1) ∧ Supported L (union L A) f (d+1) := by
  refine ⟨necessary a,?_⟩
  rintro ⟨⟨u,b⟩,h⟩
  exact ⟨u,(ViewReset.law (fun _ m => .inl m) ⟨w,a,rfl⟩).mpr ⟨b,h⟩⟩

theorem up (z : d≤n) (p : Base L f (fun _ => id) c d) : Base L f (fun _ => id) c n :=
  previewOrder (L:=L) (f:=f) z c p

#print axioms down
#print axioms necessary
#print axioms positive
#print axioms up
end ViewInterval
end Cache

import ViewBatchBound
namespace Cache
namespace ViewBatch
open ViewFirst ViewShared ViewInterval ViewLoop ViewIndex ViewReset SingletonTrace Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

variable {X E O U K : Type} {L : List (Event X E) → Prop} {P : Except E X → Prop}
  {g : Label X E O} {h : Label X E U} {f : X → K} {c : Cap K}
  {s t : O} {e : Event K E} {k : K} {r : Except E X}

variable {d : Nat} {q y : List (Event X E)} {x : Event X E}
  {g₀ : View K E → O} {A : List (Event X E) → Prop}
  {u : O → List K} {v : View K E}

variable {ts us : List (List (Event X E))}

variable {m n : Nat} {w : List (Event X E)}
  {G : Nat → View K E → O}

variable {I : Type} {R : Moves O K E} {T : I → Moves O K E}
  {J : I → Prop} {init : O → Prop} {ks : List K}

def single (g : Label X E O) (f : X → K) (t : List (Event X E)) : Moves O K E :=
  Edges (fun y => y=t) g f

theorem translate :
    attach R (single g f) A=overlay R (Edges A g f) := by
  unfold attach
  congr 1
  funext s e t
  apply propext
  constructor
  · rintro ⟨_,h,q,x,y,rfl,p,u,v⟩
    exact ⟨q,x,y,h,p,u,v⟩
  rintro ⟨q,x,y,h,p,u,v⟩
  exact ⟨_,h,q,x,y,rfl,p,u,v⟩

theorem graph (a : Init L (old f d g₀) s) :
    (∃ u, Follows (union L A) (revised L f d g₀ s) f c u) ↔
    ∃ u, Implements (attach (Edges L (old f d g₀) f) (single (revised L f d g₀ s) f) A)
      (Init L (old f d g₀)) c u := by
  rw [Obligation.extend,translate]
  exact exists_congr fun _ => (exactRule a).symm

theorem fixed (a : Init L (old f d g₀) s) :
    (∃ u, Follows (union L A) (revised L f d g₀ s) f c u) ↔
    ∀ us, Inside A us → us.length≤c.entries+1 →
      ∃ u, Follows (union L (corpus us)) (revised L f d g₀ s) f c u := by
  simp only [graph a]
  exact batch

theorem law (a : L w) :
    ViewFirst.Possible L A f w c ↔
    ∀ us, Inside A us → us.length≤c.entries+1 → ViewFirst.Possible L (corpus us) f w c := by
  obtain ⟨d,h⟩ := ViewFirst.choose (f:=f) (c:=c) a
  simp only [ViewFirst.Possible,h]
  exact fixed (g₀:=id) (s:=old f d id [] w) ⟨w,a,rfl⟩

theorem failure (a : L w) (h : ¬ViewFirst.Possible L A f w c) :
    ∃ us, Inside A us ∧ us.length≤c.entries+1 ∧ ¬ViewFirst.Possible L (corpus us) f w c := by
  apply Classical.byContradiction
  intro no
  exact h ((law a).mpr fun us m z => Classical.byContradiction fun b => no ⟨us,m,z,b⟩)

#print axioms translate
#print axioms graph
#print axioms fixed
#print axioms law
#print axioms failure
end ViewBatch
end Cache

import ViewRefineLaw
namespace Cache
namespace ViewRefine
open Recode ViewCore ViewBatch ViewFirst ViewShared ViewInterval ViewLoop ViewIndex ViewReset SingletonTrace Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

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

theorem zero (a : L w) (m : Maps (union L A) f fine projector 0)
    (h : Compatible (union L A) f fine c cap) (p : Can L A f (fun _ => id) w c 0) :
    ViewFirst.Possible L A fine w cap ↔ ViewReset.Supported L (union L A) fine 0 := by
  refine ⟨?_,fun r => ⟨0,(law a m h p).mpr r⟩⟩
  rintro ⟨n,b⟩
  exact down (Nat.zero_le _) (ViewInterval.necessary a b).2

theorem falls (m : Maps (union L A) f fine projector d)
    (b : ViewReset.Supported L (union L A) fine d) :
    ViewReset.Supported L (union L A) f d := by
  intro q x y r h
  obtain ⟨u,t,z,e⟩ := b q x y r h
  exact ⟨_,_,z,by rw [← m _ _ (.inl z),← m _ _ r,e]⟩

theorem earlier (a : L w) (m : ∀ d, ∃ r, Maps (union L A) f fine r d)
    (h : Compatible L f fine c cap) (p : First L f c (d+1))
    (b : ViewFirst.Possible L A fine w cap)
    (z : ¬ ViewFirst.Possible L A f w c) :
    ∃ j, j≤d ∧ First L fine cap j := by
  obtain ⟨r,y⟩ := m (d+1)
  have k := oldPolicy (L:=L) (projector:=r) (fun q t u => y q t (.inl u)) h p.1
  obtain ⟨j,g,l⟩ := ViewShared.least (show ∃ j, Base L fine (fun _ => id) cap j from ⟨_,k⟩)
  refine ⟨j,?_,g,l⟩
  have v := l _ k
  by_cases u : j=d+1
  · subst j
    have t := (firstLaw a ⟨g,l⟩).mp b
    exact (z ⟨_,(ViewInterval.positive a).mpr
      ⟨p.1,falls y (ViewInterval.necessary a t).2⟩⟩).elim
  omega

#print axioms zero
#print axioms falls
#print axioms earlier
end ViewRefine
end Cache

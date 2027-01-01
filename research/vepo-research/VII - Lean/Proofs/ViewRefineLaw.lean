import ViewRefineOld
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

theorem positive (a : L w) (m : Maps L f fine projector (d+1))
    (h : Compatible L f fine c cap) (p : Can L A f (fun _ => id) w c (d+1)) :
    Can L A fine (fun _ => id) w cap (d+1) ↔
      ViewReset.Supported L (union L A) fine (d+1) := by
  rw [ViewInterval.positive a]
  exact and_iff_right (oldPolicy m h (ViewInterval.necessary a p).1)

theorem image (m : Maps (union L A) f fine projector d)
    (b : union L A (q++y)) (v : known L fine d (observe fine d q y)) :
    projector (labelAt L fine w d q y)=labelAt L f w d q y := by
  obtain ⟨r,t,z,e⟩ := v
  have h : known L f d (observe f d q y) :=
    ⟨r,t,z,by rw [← m _ _ (.inl z),← m _ _ b,e]⟩
  unfold labelAt revised old
  rw [used h,used (show known L fine d (observe fine d q y) from ⟨r,t,z,e⟩)]
  exact m _ _ b

theorem keepHit (a : L w) (m : Maps (union L A) f fine projector d)
    {u : View K E → List J} (p : Follows (union L A) (labelAt L f w d) fine cap u)
    (v : ViewReset.Supported L (union L A) fine d) :
    Follows (union L A) (labelAt L fine w d) fine cap (fun r => u (projector r)) := by
  have e (q y) (z : L (q++y)) :
      projector (observe fine d q y)=labelAt L f w d q y := by
    rw [m _ _ (.inl z)]
    exact (original (s:=observe f d [] w) (g₀:=id) z).symm
  apply ViewReset.extend (g₀:=id) (s:=observe fine d [] w) ⟨w,a,rfl⟩
  · refine ⟨fun t h => ?_,fun q t h => ?_,fun q x y h => ?_⟩
    · change u (projector (observe fine d [] t))=[]
      rw [e [] t h]
      exact p.1 _ (.inl h)
    · simp only [old,id_eq,e _ _ h]
      exact p.2.1 _ _ (.inl h)
    simp only [old,id_eq,e _ _ h,e (q++[x]) y (by simpa)]
    exact p.2.2 _ _ _ (.inl h)
  intro q x y h
  cases z : x.2
  · obtain ⟨x,b⟩ := x
    change b=false at z
    subst b
    cases x <;> trivial
  change Hit (u (projector (labelAt L fine w d q (x::y)))) _
  rw [image m h (v _ _ _ h z)]
  exact (p.2.2 _ _ _ h).1

theorem law (a : L w) (m : Maps (union L A) f fine projector d)
    (h : Compatible (union L A) f fine c cap) (p : Can L A f (fun _ => id) w c d) :
    Can L A fine (fun _ => id) w cap d ↔
      ViewReset.Supported L (union L A) fine d := by
  refine ⟨fun r => (ViewInterval.necessary a r).2,?_⟩
  intro v
  obtain ⟨r,t⟩ := Recode.transfer (g:=labelAt L f w d) h.1 h.2.1 h.2.2.1 h.2.2.2 p
  exact ⟨_,keepHit a m t v⟩

#print axioms positive
#print axioms image
#print axioms keepHit
#print axioms law
end ViewRefine
end Cache

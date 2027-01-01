import ViewFaithCases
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

def Maps (L : List (Event X E) → Prop) (f : X → K) (fine : X → J)
    (projector : View J E → View K E) (d : Nat) :=
  ∀ q y, L (q++y) → projector (observe fine d q y)=observe f d q y

def recode (proj : J → K) (v : View J E) : View K E :=
  (v.1.map (encode proj),v.2.map (encode proj))

theorem compose (a : ∀ x, Acquired L x → proj (fine x)=f x) :
    Maps L f fine (recode proj) d := by
  intro q y m
  have r : ((q++y).map (encode fine)).map (encode proj)=(q++y).map (encode f) := by
    rw [List.map_map,List.map_inj_left]
    rintro ⟨x,b⟩ h
    cases x with
    | error => rfl
    | ok x =>
      obtain ⟨s,t,e⟩ := List.mem_iff_append.mp h
      have p : Acquired L x := ⟨s,b,t,e ▸ m⟩
      simp [encode,a x p]
  simp only [List.map_append] at r
  obtain ⟨b,e⟩ := List.append_inj r (by simp)
  simp only [recode,observe,List.map_take,b,e]

def Compatible (L : List (Event X E) → Prop) (f : X → K) (fine : X → J)
    (c : Cap K) (cap : Cap J) :=
  Merges L f fine ∧ c.entries≤cap.entries ∧ c.bytes≤cap.bytes ∧
    ∀ x, Demand L x → cap.weight (fine x)≤c.weight (f x)

theorem oldPolicy (m : Maps L f fine projector d) (h : Compatible L f fine c cap)
    (p : Base L f (fun _ => id) c d) : Base L fine (fun _ => id) cap d := by
  obtain ⟨v,r⟩ := Recode.transfer (g:=observe f d) h.1 h.2.1 h.2.2.1 h.2.2.2 p
  exact BudgetOrder.refinement (f:=fine) (L:=L) (g:=observe f d) (h:=observe fine d)
    projector m cap ⟨v,r⟩

#print axioms compose
#print axioms oldPolicy
end ViewRefine
end Cache

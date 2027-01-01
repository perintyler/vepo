import ViewSplitPath
namespace Cache
namespace ViewSplit
open ViewRefine Recode ViewCore ViewBatch ViewFirst ViewShared ViewInterval ViewLoop ViewIndex ViewReset SingletonTrace Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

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

variable {T : X → Prop}

def Coarsens (f : X → K) (g : X → J) := ∀ i j, f i=f j → g i=g j

theorem factor (a : X) (h : Coarsens f fine) : ∃ p : K → J, ∀ x, p (f x)=fine x := by
  classical
  refine ⟨fun k => if m : ∃ z, f z=k then fine m.choose else fine a,fun x => ?_⟩
  dsimp only
  rw [dite_eq_left (show ∃ z, f z=f x from ⟨x,rfl⟩)]
  exact h _ _ (Exists.choose_spec (show ∃ z, f z=f x from ⟨x,rfl⟩))

theorem pushReady (h : Coarsens f fine) (b : Ready L f) : Ready L fine := by
  rintro q ⟨r,z⟩ y a
  have t := b _ _ _ a
  cases z <;> cases r
  · trivial
  · trivial
  · exact t
  rename_i x
  change f x ∈ Residence.used _ at t
  change fine x ∈ Residence.used _
  rw [usedMap] at t ⊢
  obtain ⟨v,m,e⟩ := List.mem_map.mp t
  exact List.mem_map.mpr ⟨_,m,h _ _ e⟩

theorem paid (p : Can L A f G w c d) {a : X} (b : Demand (union L A) a) :
    Fits c [f a] := by
  obtain ⟨u,v⟩ := p
  obtain ⟨q,y,m⟩ := b
  have t := (v.2.2 q (.ok a,true) y m).1
  change f a∈_ at t
  exact shrink (v.2.1 _ _ m) (by simp) (by simpa)

theorem idle (a : L w) (p : Can L A f G w c d)
    (h : ¬ ∃ x, Demand (union L A) x) :
    Can L A fine (fun _ => id) w cap n := by
  have b (q : List (Event X E)) r y (m : union L A (q++(r,true)::y)) : False := by
    cases r with
    | ok x => exact h ⟨x,_,_,m⟩
    | error e => exact (p.choose_spec.2.2 _ _ _ m).1
  apply (roomLaw a (within (D:=fun _ => False) (l:=[]) (by simp [Fits]) (by simp))
    (fun x z => (h ⟨x,z⟩).elim)).mpr
  constructor
  · rintro q ⟨r,z⟩ y m
    cases z
    · cases r <;> trivial
    exact (b q r y m).elim
  rintro q ⟨r,z⟩ y m e
  change z=true at e
  subst z
  exact (b q r y m).elim

theorem coarsen (a : L w) (p : Can L A f (fun _ => id) w c d)
    (h : Coarsens f fine) {D : J → Prop} (s : Space L fine cap D)
    (r : Covers (union L A) fine D) :
    Can L A fine (fun _ => id) w cap d := by
  by_cases b : ∃ x, Demand (union L A) x
  · obtain ⟨t,e⟩ := factor b.choose h
    exact (roomLaw a s r).mpr ⟨pushReady h (prior p.choose_spec),
      falls (compose (proj:=t) (fun x _ => e x)) (ViewInterval.necessary a p).2⟩
  exact idle a p b

#print axioms factor
#print axioms pushReady
#print axioms paid
#print axioms idle
#print axioms coarsen
end ViewSplit
end Cache

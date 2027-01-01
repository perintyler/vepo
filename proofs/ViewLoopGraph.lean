import ViewIndexCases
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

def overlay (R T : Moves O K E) : Moves O K E :=
  fun s e t => R s e t ∨ (s=t ∧ e.2=true ∧ ∃ z, T s e z)

def loops (arcs : List (Arc O K E)) :=
  (arcs.filter fun a => a.event.2).map fun a => Arc.mk a.source a.event a.source

theorem loopLaw :
    relation (loops arcs) s e t ↔ s=t ∧ e.2=true ∧ ∃ z, relation arcs s e z := by
  constructor
  · intro m
    obtain ⟨⟨x,y,z⟩,v,w⟩ := List.mem_map.mp m
    have p := List.mem_filter.mp v
    cases w
    exact ⟨rfl,p.2,z,p.1⟩
  rintro ⟨rfl,w,z,m⟩
  exact List.mem_map.mpr ⟨⟨s,e,z⟩,List.mem_filter.mpr ⟨m,w⟩,rfl⟩

theorem build (l r : List (Arc O K E)) :
    relation (l++loops r)=overlay (relation l) (relation r) := by
  funext s e t
  exact propext (List.mem_append.trans (or_congr_right loopLaw))

theorem short (arcs : List (Arc O K E)) :
    (loops arcs).length≤arcs.length := by
  simp [loops,List.length_filter_le]

theorem policy {i : O → Prop} :
    Implements (overlay R T) i c u ↔ Implements R i c u ∧
      ∀ s e t, T s e t → Hit (u s) e := by
  constructor
  · rintro ⟨z,b,p⟩
    refine ⟨⟨z,b,fun _ _ _ m => p _ _ _ (.inl m)⟩,?_⟩
    rintro s ⟨x,v⟩ t m
    cases v
    · exact True.intro
    exact (p _ _ _ (.inr ⟨rfl,rfl,t,m⟩)).1
  rintro ⟨⟨z,b,p⟩,h⟩
  refine ⟨z,b,?_⟩
  rintro s e t (a|⟨rfl,_,v,m⟩)
  · exact p _ _ _ a
  exact ⟨h _ _ _ m,fun _ w => .inl w⟩

#print axioms loopLaw
#print axioms build
#print axioms short
#print axioms policy
end ViewLoop
end Cache

import ViewSplitLaw
namespace Cache
namespace ViewBundle
open ViewSplit ViewRefine Recode ViewCore ViewBatch ViewFirst ViewShared ViewInterval ViewLoop ViewIndex ViewReset SingletonTrace Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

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

def Bundles (T : X → Prop) (f : X → K) (c : Cap K) (r : X → J) (cap : Cap J) :=
  ∀ l : List X, (∀ x∈l, T x) → Fits c (pack f l) → Fits cap (pack r l)

theorem packed (b : Fits c (l.map f)) : Fits c (pack f l) := by
  apply shrink b (distinct ..)
  intro k m
  exact List.mem_map.mpr (Cache.mem.mp m)

theorem lists (a : Merges L f fine) (r : Targets L T)
    (z : Bundles T f c fine cap) (h : Obligation.Space (Edges L g f) c) :
    Obligation.Space (Edges L g fine) cap := by
  intro t
  obtain ⟨p,e,u⟩ := Recode.choose (u:=Obligation.least h t) (fun _ m =>
    owns ((Obligation.mem h).mp m))
  have v := Obligation.fits h t
  rw [← e] at v
  refine ⟨pack fine p,z _ (fun x m => r _ (u x m)) (packed v),?_⟩
  intro j m
  obtain ⟨x,b,rfl,l⟩ := supply a m
  have y := (Obligation.mem h).mpr l
  rw [← e] at y
  obtain ⟨v,q,i⟩ := List.mem_map.mp y
  exact Cache.mem.mpr ⟨v,q,a x b v (success (u v q)) i⟩

theorem fixed (a : Merges L f fine) (r : Targets L T) (z : Bundles T f c fine cap) :
    (∃ u, Follows L g f c u) → ∃ u, Follows L g fine cap u := by
  rw [Obligation.criterion,Obligation.criterion]
  rintro ⟨p,q,v⟩
  refine ⟨?_,?_,lists a r z v⟩
  · rintro _ e _ ⟨l,⟨x,w⟩,t,m,rfl,u,rfl⟩
    cases x with
    | ok => cases u
    | error y =>
      cases u
      exact p _ _ _ ⟨l,_,t,m,rfl,rfl,rfl⟩
  intro s i k m
  obtain ⟨x,_,_,y⟩ := supply a m
  exact q s i _ y

#print axioms packed
#print axioms lists
#print axioms fixed
end ViewBundle
end Cache

import ViewMergeRoom
namespace Cache
namespace ViewMerge
open ViewBundle ViewSplit ViewRefine Recode ViewCore ViewBatch ViewFirst ViewShared ViewInterval ViewLoop ViewIndex ViewReset SingletonTrace Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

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

variable {i j a b : X}

def Rule (T : X → Prop) (f : X → K) (c : Cap K) (fine : X → J) (cap : Cap J) :=
  NoSplit T f c fine ∧
    ((Coarsens fine f ∧ ViewBundle.Short T f c fine cap) ∨ Limited T f c fine cap)

theorem merged (h : ¬Coarsens fine f) : ∃ i j, f i≠f j ∧ fine i=fine j := by
  apply Classical.byContradiction
  intro n
  exact h (fun i j e => Classical.byContradiction (fun g => n ⟨i,j,g,e⟩))

theorem required (p : PreservesAt E T f c fine cap 0) : Rule T f c fine cap := by
  refine ⟨obstruction p,?_⟩
  by_cases h : Coarsens fine f
  · exact .inl ⟨h,ViewBundle.small (ViewBundle.need p)⟩
  obtain ⟨_,_,e,z⟩ := merged h
  exact .inr (limited (together e z p))

theorem transfer (p : Rule T f c fine cap) : PreservesEach E T f c fine cap := by
  rcases p with ⟨ns,⟨r,b⟩|h⟩
  · exact ViewBundle.sufficient r ns (ViewBundle.bound ns b)
  exact ViewMerge.sufficient ns (enough h)

theorem law :
    (PreservesAt E T f c fine cap 0 ↔ Rule T f c fine cap) ∧
    (ViewBundle.Any E T f c fine cap ↔ Rule T f c fine cap) ∧
    (PreservesEach E T f c fine cap ↔ Rule T f c fine cap) := by
  exact ⟨⟨required,fun h => zeroTest (relax (transfer h))⟩,
    ⟨fun h => required (zeroTest h),fun h => relax (transfer h)⟩,
    ⟨fun h => required (zeroTest (relax h)),transfer⟩⟩

theorem strict (e : f i≠f j) (z : fine i=fine j) :
    ViewBundle.Any E T f c fine cap ↔ NoSplit T f c fine ∧ Together T f c fine cap := by
  constructor
  · intro h
    have p := zeroTest h
    exact ⟨obstruction p,enough (limited (together e z p))⟩
  exact fun ⟨ns,u⟩ => relax (ViewMerge.sufficient ns u)

theorem independent {U : Type} :
    ViewBundle.Any E T f c fine cap ↔ PreservesEach U T f c fine cap :=
  (ViewMerge.law (E:=E)).2.1.trans (ViewMerge.law (E:=U)).2.2.symm

#print axioms merged
#print axioms required
#print axioms transfer
#print axioms law
#print axioms strict
#print axioms independent
end ViewMerge
end Cache

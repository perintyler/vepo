import ViewBundleSet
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

theorem atDepth (a : L w) (m : Maps (union L A) f fine projector d)
    (h : Merges (union L A) f fine) (r : Targets (union L A) T)
    (z : Bundles T f c fine cap) (p : Can L A f (fun _ => id) w c d) :
    Can L A fine (fun _ => id) w cap d ↔ ViewReset.Supported L (union L A) fine d := by
  refine ⟨fun b => (ViewInterval.necessary a b).2,?_⟩
  intro v
  obtain ⟨u,t⟩ := fixed (g:=labelAt L f w d) h r z p
  exact ⟨_,keepHit a m t v⟩

theorem sufficient (ref : Coarsens fine f) (ns : NoSplit T f c fine)
    (z : Bundles T f c fine cap) : PreservesEach E T f c fine cap := by
  intro L A w a t d p
  by_cases b : ∃ x, Demand (union L A) x
  · obtain ⟨x,r⟩ := b
    have h := ns ⟨x,t x r,paid p r⟩
    obtain ⟨v,e⟩ := factor x ref
    obtain ⟨y,g⟩ := factor x h
    have m : Merges (union L A) f fine := fun i _ j _ k => h j i k
    exact (atDepth a (compose (proj:=v) (fun i _ => e i)) m t z p).mpr
      (falls (compose (proj:=y) (fun i _ => g i)) (ViewInterval.necessary a p).2)
  exact idle a p b

def Any (E : Type) (T : X → Prop) (f : X → K) (c : Cap K)
    (fine : X → J) (cap : Cap J) :=
  ∀ (L A : List (Event X E) → Prop) w, L w → Targets (union L A) T →
    ViewFirst.Possible L A f w c → ViewFirst.Possible L A fine w cap

theorem relax (h : PreservesEach E T f c fine cap) : Any E T f c fine cap := by
  rintro L A w a r ⟨d,p⟩
  exact ⟨d,h L A w a r d p⟩

theorem zeroTest (h : Any E T f c fine cap) : PreservesAt E T f c fine cap 0 :=
  fun L A w a r p => h L A w a r ⟨0,p⟩

#print axioms atDepth
#print axioms sufficient
#print axioms relax
#print axioms zeroTest
end ViewBundle
end Cache

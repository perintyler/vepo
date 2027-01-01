import ViewMinimumPool
namespace Cache
namespace ViewMinimum
open ViewProbes ViewSample ViewCertificate ViewMerge ViewBundle ViewSplit ViewRefine Recode ViewCore ViewBatch ViewFirst ViewShared ViewInterval ViewLoop ViewIndex ViewReset SingletonTrace Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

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

variable {xs ys : List X} {ok : X → Bool}

variable {bs : List X}

variable [DecidableEq K] [DecidableEq J]


def shortest (ys : List X) (ok : X → Bool) (f : X → K) (fine : X → J) :=
  let bs := basis ys ok f
  pick (fun l => ViewProbes.compare l ys ok f fine) ys
    ((extras ys).map fun l => bs++l)

theorem calibrated (r : Adequate ys ok f fine) :
    ViewProbes.compare xs ys ok f fine=true ↔ Adequate xs ok f fine :=
  (compareLaw (E:=Unit) (ViewSample.law.mpr r)).trans ViewSample.law

theorem correct (r : Adequate ys ok f fine) :
    Adequate (shortest ys ok f fine) ok f fine ∧ shortest ys ok f fine⊆ys := by
  have h := chosen (pool:=(extras ys).map fun l => basis ys ok f++l)
    (test:=fun l => ViewProbes.compare l ys ok f fine) (start:=ys) ((calibrated r).mpr r)
  refine ⟨(calibrated r).mp h.1,?_⟩
  rcases h.2 with u|u
  · rw [show shortest ys ok f fine=ys from u]
    exact List.Subset.refl ys
  obtain ⟨l,m,v⟩ := List.mem_map.mp u
  rw [← show basis ys ok f++l=shortest ys ok f fine from v]
  intro x b
  rcases List.mem_append.mp b with t|t
  · exact (List.mem_filter.mp (included _ _ t)).1
  exact (candidates.mp m).1 t

theorem lowerCandidate (r : Adequate ys ok f fine) (h : l⊆ys) (b : l.length≤2)
    (v : Adequate (basis ys ok f++l) ok f fine) :
    (shortest ys ok f fine).length≤(basis ys ok f++l).length :=
  ViewMinimum.least (test:=fun t => ViewProbes.compare t ys ok f fine)
    (List.mem_map.mpr ⟨l,candidates.mpr ⟨h,b⟩,rfl⟩) ((calibrated r).mpr v)

theorem minimum (r : Adequate ys ok f fine) (t : xs⊆ys) (v : Adequate xs ok f fine) :
    (shortest ys ok f fine).length≤xs.length := by
  obtain ⟨l,m,b,d,u⟩ := exchange (make r.1) v
  exact Nat.le_trans (lowerCandidate r (fun _ z => t (m z)) b u) d

theorem overhead (r : Adequate ys ok f fine) :
    (basis ys ok f).length≤(shortest ys ok f fine).length ∧
    (shortest ys ok f fine).length≤(basis ys ok f).length+2 := by
  obtain ⟨l,m,b,_,v⟩ := exchange (make r.1) r
  refine ⟨bound (make r.1) (ViewMinimum.correct r).1.1,?_⟩
  have h := lowerCandidate r m b v
  rw [List.length_append] at h
  omega

theorem global (r : Complete ys) :
    Uniform E (shortest ys ok f fine) ok f fine ∧
      ∀ l, Uniform U l ok f fine → (shortest ys ok f fine).length≤l.length := by
  have v : Adequate ys ok f fine :=
    (ViewSample.law (E:=Unit)).mp (fun _ _ => ViewCertificate.law r)
  exact ⟨ViewSample.law.mpr (ViewMinimum.correct v).1,
    fun _ u => minimum v (fun x _ => r x) (ViewSample.law.mp u)⟩

#print axioms calibrated
#print axioms correct
#print axioms lowerCandidate
#print axioms minimum
#print axioms overhead
#print axioms global
end ViewMinimum
end Cache

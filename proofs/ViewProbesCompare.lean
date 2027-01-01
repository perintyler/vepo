import ViewProbesTest
namespace Cache
namespace ViewProbes
open ViewSample ViewCertificate ViewMerge ViewBundle ViewSplit ViewRefine Recode ViewCore ViewBatch ViewFirst ViewShared ViewInterval ViewLoop ViewIndex ViewReset SingletonTrace Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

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

variable [DecidableEq K] [DecidableEq J]

theorem compareLaw (r : Uniform E ys ok f fine) :
    ViewProbes.compare xs ys ok f fine=true ↔ Uniform E xs ok f fine := by
  unfold ViewProbes.compare
  rw [List.all_eq_true]
  refine ⟨?_,fun p _ _ => (sameIff r).mpr (p _ _).mp⟩
  intro h
  have reach := (ViewSample.law.mp r).1
  have covers (x) (e : ok x=true) : f x∈eligible ys ok f := key.mpr (reach x e)
  unfold tests at h
  dsimp only at h
  split at h
  · next z =>
    have n : ¬∃ x, ok x=true := by
      rintro ⟨x,e⟩
      have m := covers x e
      rw [List.head?_eq_none_iff.mp z] at m
      cases m
    exact ViewSample.sufficient ⟨fun x e => (n ⟨x,e⟩).elim,fun u => (n u).elim⟩
  next k z =>
    obtain ⟨x,_,e,t⟩ := key.mp (List.mem_of_mem_head? z)
    apply ViewProbes.law.mpr
    refine ⟨fun a b => (sameIff r).mp (h (onlyKey (f a),deny J) ?_),
      fun _ => ⟨x,e,(sameIff r).mp (h (onlyKey (f x),slot J) ?_)⟩,
      (sameIff r).mp (h (slot K,slot J) (by simp))⟩
    · exact .tail _ (.tail _ (List.mem_map.mpr ⟨f a,covers a b,rfl⟩))
    simp [t]

theorem universal (r : Complete ys) :
    ViewProbes.compare xs ys ok f fine=true ↔ Adequate xs ok f fine :=
  (compareLaw (E:=Unit) (fun _ _ => ViewCertificate.law r)).trans ViewSample.law

theorem transfer (r : Uniform E ys ok f fine) (b : ViewProbes.compare xs ys ok f fine=true) :
    scan xs ok f c fine cap=none ↔ ViewBundle.Any U (AllowedHit ok) f c fine cap :=
  (ViewSample.allErrors.mp ((compareLaw r).mp b)) c cap

#print axioms compareLaw
#print axioms universal
#print axioms transfer
end ViewProbes
end Cache

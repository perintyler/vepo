import ViewProtectedPair
namespace Cache
namespace ViewProtected
open ViewMinimum ViewProbes ViewSample ViewCertificate ViewMerge ViewBundle ViewSplit ViewRefine Recode ViewCore ViewBatch ViewFirst ViewShared ViewInterval ViewLoop ViewIndex ViewReset SingletonTrace Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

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


theorem cost (p : Protected ok f fine) (r : Adequate ys ok f fine) :
    (Stable ok f fine ↔
      (shortest ys ok f fine).length=(basis ys ok f).length) ∧
    (¬Stable ok f fine ↔
      (shortest ys ok f fine).length=(basis ys ok f).length+2) := by
  have b := make r.1
  have u := ViewMinimum.overhead r
  by_cases h : Stable ok f fine
  · have a : Adequate (basis ys ok f) ok f fine :=
      ⟨b.1,fun z _ => ⟨(h z).1,fun _ => (h z).2⟩⟩
    have m := ViewMinimum.minimum r
      (xs:=basis ys ok f) (fun _ v => (List.mem_filter.mp (included _ _ v)).1) a
    exact ⟨⟨fun _ => Nat.le_antisymm m u.1,fun _ => h⟩,⟨fun z => (z h).elim,by omega⟩⟩
  have g := gap p b (ViewMinimum.correct r).1 h
  exact ⟨⟨fun z => (h z).elim,by omega⟩,⟨fun _ => Nat.le_antisymm u.2 g,fun _ => h⟩⟩

omit [DecidableEq J] in
theorem noDuplicates (d : l.Nodup) (h : ∀ x∈l, ok x=true) (p : Identified ok f) :
    reps f l=l := by
  induction l with
  | nil => rfl
  | cons a l ih =>
    obtain ⟨z,r⟩ := List.nodup_cons.mp d
    have v : f a∉l.map f := by
      intro m
      obtain ⟨b,u,e⟩ := List.mem_map.mp m
      exact z ((p a (h a (by simp)) b e.symm) ▸ u)
    simp [reps,ih r (fun _ m => h _ (.tail _ m)),v]

theorem law (d : ys.Nodup) (r : Complete ys)
    (h : Identified ok f) (v : Identified ok fine) :
    (Stable ok f fine ↔
      (shortest ys ok f fine).length=(ys.filter ok).length) ∧
    (¬Stable ok f fine ↔
      (shortest ys ok f fine).length=(ys.filter ok).length+2) := by
  have u := cost (ys:=ys) (protect h v)
    ((ViewSample.law (E:=Unit)).mp (fun _ _ => ViewCertificate.law r))
  have e : basis ys ok f=ys.filter ok :=
    noDuplicates (d.filter _) (fun _ m => (List.mem_filter.mp m).2) h
  rwa [e] at u

#print axioms cost
#print axioms noDuplicates
#print axioms law
end ViewProtected
end Cache

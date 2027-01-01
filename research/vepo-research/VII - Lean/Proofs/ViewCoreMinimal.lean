import ViewCoreTrim
namespace Cache
namespace ViewCore
open ViewBatch ViewFirst ViewShared ViewInterval ViewLoop ViewIndex ViewReset SingletonTrace Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

variable {X E O U K : Type} {L : List (Event X E) → Prop} {P : Except E X → Prop}
  {g : Label X E O} {h : Label X E U} {f : X → K} {c : Cap K}
  {s t : O} {e : Event K E} {k : K} {r : Except E X}

variable {d : Nat} {q y : List (Event X E)} {x : Event X E}
  {g₀ : View K E → O} {A : List (Event X E) → Prop}
  {u : O → List K} {v : View K E}

variable {ts us : List (List (Event X E))}

variable {m n : Nat} {w : List (Event X E)}
  {G : Nat → View K E → O}

variable {I : Type} {test : List I → Bool} {xs ys pre : List I}

theorem omitOne {x : I} (h : ys ⊆ pre++x::xs) (b : x∉ys) : ys ⊆ pre++xs := by
  intro z r
  rcases List.mem_append.mp (h r) with a|a
  · exact List.mem_append.mpr (.inl a)
  rcases List.mem_cons.mp a with rfl|a
  · exact (b r).elim
  exact List.mem_append.mpr (.inr a)

theorem need (h : lower test) (r : ys ⊆ pre++trim test pre xs) (b : test ys=false) :
    trim test pre xs ⊆ ys := by
  induction xs generalizing pre with
  | nil => exact List.nil_subset _
  | cons x xs ih =>
    rw [trim] at r ⊢
    split at r
    · rename_i m
      rw [ite_eq_left m]
      have v : x∈ys := by
        apply Classical.byContradiction
        intro u
        have sub : ys⊆pre++xs := (omitOne r u).trans
          (fun _ e => List.mem_append.mpr ((List.mem_append.mp e).imp id (fun v => ordered.subset v)))
        have w := h sub m
        simp [b] at w
      intro z e
      rcases List.mem_cons.mp e with rfl|e
      · exact v
      exact ih (pre:=pre++[x]) (by simpa) e
    · rename_i m
      rw [ite_eq_right m]
      exact ih r

theorem unique (h : lower test) (b : test (pre++xs)=false) :
    (trim test pre xs).Nodup := by
  induction xs generalizing pre with
  | nil => exact List.nodup_nil
  | cons x xs ih =>
    rw [trim]
    split
    · rename_i m
      apply List.nodup_cons.mpr
      refine ⟨?_,ih (by simpa)⟩
      intro e
      have v : x∈xs := ordered.subset e
      have sub : pre++x::xs ⊆ pre++xs := by
        intro y t
        simp only [List.mem_append,List.mem_cons] at t ⊢
        grind
      have w := h sub m
      simp [b] at w
    · rename_i m
      exact ih (by simpa using m)

def extract (test : List I → Bool) (xs : List I) :=
  if test xs then none else some (trim test [] xs)

theorem nothing : extract test xs=none ↔ test xs=true := by
  simp [extract]

theorem certificate (h : lower test) (a : extract test xs=some ys) :
    ys.Sublist xs ∧ ys.Nodup ∧ test ys=false ∧
      ∀ zs, zs⊆ys → test zs=false → ys⊆zs := by
  unfold extract at a
  split at a
  · cases a
  rename_i b
  cases a
  have u : test ([]++xs)=false := by simpa using b
  exact ⟨ordered,unique h u,bad u,fun _ r v => need h r v⟩

#print axioms omitOne
#print axioms need
#print axioms unique
#print axioms nothing
#print axioms certificate
end ViewCore
end Cache

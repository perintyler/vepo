import ViewMergeLaw
namespace Cache
namespace ViewCertificate
open ViewMerge ViewBundle ViewSplit ViewRefine Recode ViewCore ViewBatch ViewFirst ViewShared ViewInterval ViewLoop ViewIndex ViewReset SingletonTrace Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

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

inductive Failure (X : Type) where
  | split (a i j : X)
  | load (l : List X)
  | merge (i j : X) (l : List X)
deriving Repr

def Active (T : X → Prop) (f : X → K) (c : Cap K) (x : X) := T x ∧ Fits c [f x]

def Valid (T : X → Prop) (f : X → K) (c : Cap K) (g : X → J) (d : Cap J) :
    Failure X → Prop
  | .split a i j => Active T f c a ∧ f i=f j ∧ g i≠g j
  | .load l => (∀ x∈l, T x) ∧ Fits c (pack f l) ∧ ¬Fits d (pack g l)
  | .merge i j l => f i≠f j ∧ g i=g j ∧ (∀ x∈l, Active T f c x) ∧ ¬Fits d (pack g l)

theorem refutes {b : Failure X} (h : Valid T f c fine cap b) :
    ¬PreservesAt E T f c fine cap 0 := by
  intro p
  cases b with
  | split a i j => exact h.2.2 (obstruction p ⟨a,h.1⟩ i j h.2.1)
  | load l => exact h.2.2 (ViewBundle.need p l h.1 h.2.1)
  | merge i j l => exact h.2.2.2 (together h.1 h.2.1 p l h.2.2.1)

def Complete (xs : List X) := ∀ x, x∈xs

def pairs (xs : List X) := xs.flatMap fun x => xs.map fun y => (x,y)

variable [DecidableEq K] [DecidableEq J]

def mismatch (xs : List X) (f : X → K) (g : X → J) :=
  (pairs xs).find? fun p => decide (f p.1=f p.2 ∧ g p.1≠g p.2)

theorem found (h : mismatch xs f fine=some (i,j)) : f i=f j ∧ fine i≠fine j := by
  unfold mismatch at h
  have b := List.find?_some h
  simpa using b

theorem missing (cov : Complete xs) (h : mismatch xs f fine=none) : Coarsens f fine := by
  unfold mismatch at h
  intro i j e
  have p : (i,j)∈pairs xs :=
    List.mem_flatMap.mpr ⟨i,cov i,List.mem_map.mpr ⟨j,cov j,rfl⟩⟩
  exact Classical.byContradiction fun b => (List.find?_eq_none.mp h) _ p
    (decide_eq_true ⟨e,b⟩)

#print axioms refutes
#print axioms found
#print axioms missing
end ViewCertificate
end Cache

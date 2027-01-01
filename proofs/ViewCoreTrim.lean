import ViewBatchSharp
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

def lower (test : List I → Bool) :=
  ∀ {xs ys}, xs ⊆ ys → test ys=true → test xs=true

def trim (test : List I → Bool) (pre : List I) : List I → List I
  | [] => []
  | x::xs =>
    if test (pre++xs) then x::trim test (pre++[x]) xs
    else trim test pre xs

def calls (test : List I → Bool) (pre : List I) : List I → List (List I)
  | [] => []
  | x::xs =>
    (pre++xs)::(if test (pre++xs) then calls test (pre++[x]) xs else calls test pre xs)

theorem count : (calls test pre xs).length=xs.length := by
  induction xs generalizing pre with
  | nil => rfl
  | cons x xs ih =>
    rw [calls,List.length_cons,List.length_cons]
    split <;> rw [ih]

theorem ordered : (trim test pre xs).Sublist xs := by
  induction xs generalizing pre with
  | nil => exact .slnil
  | cons x xs ih =>
    rw [trim]
    split
    · exact .cons_cons _ ih
    exact .cons _ ih

theorem bad (v : test (pre++xs)=false) : test (pre++trim test pre xs)=false := by
  induction xs generalizing pre with
  | nil => exact v
  | cons x xs ih =>
    rw [trim]
    split
    · rw [← List.singleton_append,← List.append_assoc]
      exact ih (by simpa)
    exact ih (by simpa using ‹¬test (pre++xs)=true›)

#print axioms count
#print axioms ordered
#print axioms bad
end ViewCore
end Cache

import ViewCoreTest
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

def explain (us : List (List (Event Nat Unit))) :=
  diagnose [ViewFirst.pair] us id ViewFirst.pair SingletonTrace.enough

def sizeOfCore (us : List (List (Event Nat Unit))) :=
  (explain us).map List.length

theorem order :
    sizeOfCore [[a1],extra 0,extra 1]=some 2 ∧
    sizeOfCore [extra 0,extra 1,[a1]]=some 1 ∧
    sizeOfCore [[a1]]=some 1 := by
  decide +kernel

theorem repeats :
    sizeOfCore [extra 0,extra 0,extra 1,extra 1]=some 2 ∧
    sizeOfCore [extra 0,extra 0]=none ∧
    (diagnose [[a1]] [extra 0] id [a1] SingletonTrace.enough).map List.length=some 0 := by
  decide +kernel

#print axioms order
#print axioms repeats
end ViewCore
end Cache

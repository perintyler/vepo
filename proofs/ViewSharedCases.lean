import ViewSharedTest
namespace Cache
namespace ViewShared
open ViewInterval ViewLoop ViewIndex ViewReset SingletonTrace Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

variable {X E O U K : Type} {L : List (Event X E) → Prop} {P : Except E X → Prop}
  {g : Label X E O} {h : Label X E U} {f : X → K} {c : Cap K}
  {s t : O} {e : Event K E} {k : K} {r : Except E X}

variable {d : Nat} {q y : List (Event X E)} {x : Event X E}
  {g₀ : View K E → O} {A : List (Event X E) → Prop}
  {u : O → List K} {v : View K E}

variable {ts us : List (List (Event X E))}

variable {m n : Nat} {w : List (Event X E)}
  {G : Nat → View K E → O}

variable {p : View K E → List K} {D : Label X E Nat}

variable [DecidableEq K] [DecidableEq E]

local instance : DecidableEq (Except E K) := by
  intro x y
  cases x with
  | ok a =>
    cases y with
    | ok b => exact decidable_of_iff (a=b) ⟨fun e => congrArg Except.ok e,Except.ok.inj⟩
    | error _ => exact isFalse (by intro e;cases e)
  | error a =>
    cases y with
    | ok _ => exact isFalse (by intro e;cases e)
    | error b => exact decidable_of_iff (a=b) ⟨fun e => congrArg Except.error e,Except.error.inj⟩

def select (ts : List (List (Event X E))) (f : X → K) (w : List (Event X E))
    (D : Label X E Nat) : Label X E (View K E) :=
  fun q y => let d := D q y
             old f d (dispatch ts f d id (observe f d [] w)) q y

theorem selectEq : select ts f w D=mixed (corpus ts) f w D := by
  funext q y
  simp only [select,ViewIndex.correct]
  rfl

def gradual (q _ : List (Event Nat Unit)) := 2-q.length

def sample (D : Label Nat Unit Nat) :=
  let g := select [mainTrace] id mainTrace D
  let u := joint [mainTrace] [added] id mainTrace SingletonTrace.enough
  [u (g [a0] [err]),u (g [a0,err] [])]

theorem switchCases :
    sample gradual=[[0],[0]] ∧ sample cutOff=[[],[0]] ∧
    Compile.test [mainTrace,added] (select [mainTrace] id mainTrace gradual) id
      SingletonTrace.enough=true ∧
    Compile.test [mainTrace,added] (select [mainTrace] id mainTrace cutOff) id
      SingletonTrace.enough=false := by
  decide +kernel

#print axioms selectEq
#print axioms switchCases
end ViewShared
end Cache

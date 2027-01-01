import ViewIndexTest
namespace Cache
namespace ViewIndex
open ViewReset SingletonTrace Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

variable {X E O U K : Type} {L : List (Event X E) → Prop} {P : Except E X → Prop}
  {g : Label X E O} {h : Label X E U} {f : X → K} {c : Cap K}
  {s t : O} {e : Event K E} {k : K} {r : Except E X}

variable {d : Nat} {q y : List (Event X E)} {x : Event X E}
  {g₀ : View K E → O} {A : List (Event X E) → Prop}
  {u : O → List K} {v : View K E}

variable {ts us : List (List (Event X E))}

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

def records : List (List (Event Nat Unit)) := [[a0,a1]]
def longer : List (List (Event Nat Unit)) := [[a0,a1,a0]]

def clock (v : View Nat Unit) := v.1.length

def results (d : Nat) :=
  [Compile.test records (old id d clock) id SingletonTrace.enough,
   marks records longer id d, valid records longer id d clock SingletonTrace.enough,
   Compile.test (records++longer) (old id d (dispatch records id d clock 0)) id
    SingletonTrace.enough]

theorem loses : results 1=[true,true,true,true] ∧ results 2=[true,false,false,false] := by
  decide +kernel

theorem shallow :
    valid [[a0]] records id 0 blur SingletonTrace.enough=true ∧
    Compile.test ([[a0]]++records) (old id 0 (dispatch [[a0]] id 0 blur ())) id
      SingletonTrace.enough=false := by
  decide +kernel

#print axioms loses
#print axioms shallow
end ViewIndex
end Cache

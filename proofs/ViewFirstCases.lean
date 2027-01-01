import ViewFirstTest
namespace Cache
namespace ViewFirst
open ViewShared ViewInterval ViewLoop ViewIndex ViewReset SingletonTrace Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

variable {X E O U K : Type} {L : List (Event X E) → Prop} {P : Except E X → Prop}
  {g : Label X E O} {h : Label X E U} {f : X → K} {c : Cap K}
  {s t : O} {e : Event K E} {k : K} {r : Except E X}

variable {d : Nat} {q y : List (Event X E)} {x : Event X E}
  {g₀ : View K E → O} {A : List (Event X E) → Prop}
  {u : O → List K} {v : View K E}

variable {ts us : List (List (Event X E))}

variable {m n : Nat} {w : List (Event X E)}
  {G : Nat → View K E → O}

variable {p : View K E → List K}

def request (k : Nat) : Event Nat Unit := (.ok k,true)
def pair : List (Event Nat Unit) := [a0,(.ok 1,false)]
def extra (k : Nat) := pair++[request k]

theorem apart :
    chooseDepth [pair] id pair SingletonTrace.enough=0 ∧
    testAny [pair] [extra 0] id pair SingletonTrace.enough=true ∧
    testAny [pair] [extra 1] id pair SingletonTrace.enough=true ∧
    testAny [pair] [extra 0,extra 1] id pair SingletonTrace.enough=false := by
  decide +kernel

theorem fails :
    ¬Possible (corpus [pair]) (corpus [extra 0,extra 1]) id pair SingletonTrace.enough := by
  intro t
  have z := (ViewFirst.law (ts:=[pair]) (w:=pair) (by simp)).mpr t
  rw [apart.2.2.2] at z
  cases z

theorem requiresPreview :
    chooseDepth [extra 0,extra 1] id (extra 0) SingletonTrace.enough=1 ∧
    testAny [extra 0,extra 1] [extra 0++[a0]] id (extra 0) SingletonTrace.enough=true := by
  decide +kernel

#print axioms apart
#print axioms fails
#print axioms requiresPreview
end ViewFirst
end Cache

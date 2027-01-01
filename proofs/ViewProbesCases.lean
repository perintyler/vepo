import ViewProbesCompare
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

def permit (x : Nat) := decide (x<2)

def sourceCode (x : Nat) := if x==4 then 2 else x
def destCode (x : Nat) := if x==3 then 2 else x

def outcomes (xs : List Nat) (f g : Nat → Nat) :=
  let ys := [0,1,2,3,4]
  (tests ys permit f Nat).map fun p => same xs ys permit f g p.1 p.2

theorem deletions :
    outcomes [0,1] id destCode=[false,true,true,true] ∧
    outcomes [0,1,2,3] sourceCode destCode=[true,false,true,true] ∧
    ((outcomes [0] id id=[true,true,true,false] ∧ outcomes [1] id id=[true,true,false,true]) ∨
     (outcomes [1] id id=[true,true,true,false] ∧ outcomes [0] id id=[true,true,false,true])) := by
  decide +kernel

theorem twoOmissions :
    ViewProbes.compare [0] [0] permit id id=true ∧
    ViewProbes.compare [0] [0,1] permit id id=false := by
  decide +kernel

#print axioms deletions
#print axioms twoOmissions
end ViewProbes
end Cache

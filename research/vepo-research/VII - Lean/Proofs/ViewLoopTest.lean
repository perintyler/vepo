import ViewLoopRule
namespace Cache
namespace ViewLoop
open ViewIndex ViewReset SingletonTrace Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

variable {X E O U K : Type} {L : List (Event X E) → Prop} {P : Except E X → Prop}
  {g : Label X E O} {h : Label X E U} {f : X → K} {c : Cap K}
  {s t : O} {e : Event K E} {k : K} {r : Except E X}

variable {d : Nat} {q y : List (Event X E)} {x : Event X E}
  {g₀ : View K E → O} {A : List (Event X E) → Prop}
  {u : O → List K} {v : View K E}

variable {ts us : List (List (Event X E))}

variable {R T : Moves O K E} {a : Arc O K E}
  {arcs : List (Arc O K E)}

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

variable [DecidableEq O]

def graphOf (ts us : List (List (Event X E))) (f : X → K) (d : Nat)
    (g₀ : View K E → O) (s : O) :=
  Compile.graph ts (old f d g₀) f ++
    loops (Compile.graph us (old f d (dispatch ts f d g₀ s)) f)

def run (ts us : List (List (Event X E))) (f : X → K) (d : Nat)
    (g₀ : View K E → O) (s : O) (c : Cap K) :=
  Holding.check (graphOf ts us f d g₀ s) (Compile.initial ts (old f d g₀)) c

def resident (ts us : List (List (Event X E))) (f : X → K) (d : Nat)
    (g₀ : View K E → O) (s : O) :=
  holding (table (graphOf ts us f d g₀ s))

omit [DecidableEq K] [DecidableEq E] [DecidableEq O] in
theorem unite : corpus (ts++us)=union (corpus ts) (corpus us) :=
  funext fun _ => propext List.mem_append

theorem law (a : Init (corpus ts) (old f d g₀) s) :
    run ts us f d g₀ s c=Compile.test (ts++us) (old f d (dispatch ts f d g₀ s)) f c := by
  apply Bool.eq_iff_iff.mpr
  rw [run,Holding.law,graphOf,build,Compile.edges,Compile.edges,Compile.starts,Compile.law,
    Obligation.extend,unite,ViewIndex.correct]
  exact exists_congr fun _ => exactRule a

theorem witness (a : Init (corpus ts) (old f d g₀) s) (h : run ts us f d g₀ s c=true) :
    Follows (corpus (ts++us)) (old f d (dispatch ts f d g₀ s)) f c
      (resident ts us f d g₀ s) := by
  have m := Holding.witness h
  rw [Compile.starts] at m
  generalize w : holding (table (graphOf ts us f d g₀ s))=u at m
  rw [resident,w,unite,ViewIndex.correct]
  rw [graphOf,build,Compile.edges,Compile.edges,ViewIndex.correct] at m
  exact (equivalence.mp ((exactRule a).mp m)).1

#print axioms unite
#print axioms law
#print axioms witness
end ViewLoop
end Cache

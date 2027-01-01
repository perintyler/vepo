import ViewProbesLaw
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

variable [DecidableEq K] [DecidableEq J]

def same (xs ys : List X) (ok : X → Bool) (f : X → K) (fine : X → J)
    (c : Cap K) (cap : Cap J) :=
  (scan xs ok f c fine cap).isNone == (scan ys ok f c fine cap).isNone

def eligible (ys : List X) (ok : X → Bool) (f : X → K) :=
  distinctList ((ys.filter ok).map f)

def tests (ys : List X) (ok : X → Bool) (f : X → K) (J : Type) : List (Cap K × Cap J) :=
  let ks := eligible ys ok f
  let cases := ks.map fun k => (onlyKey k,deny J)
  match ks.head? with
  | none => []
  | some k => (slot K,slot J)::(onlyKey k,slot J)::cases

def compare (xs ys : List X) (ok : X → Bool) (f : X → K) (fine : X → J) :=
  (tests ys ok f J).all fun p => same xs ys ok f fine p.1 p.2

omit [DecidableEq J] in
theorem key : k∈eligible ys ok f ↔ ∃ x∈ys, ok x=true ∧ f x=k := by
  simp [eligible,members,and_assoc]

omit [DecidableEq J] in
theorem distinctKeys : (eligible ys ok f).Nodup := Holding.unique _

omit [DecidableEq J] in
theorem length :
    (tests ys ok f J).length=
      if (eligible ys ok f).isEmpty then 0 else (eligible ys ok f).length+2 := by
  unfold tests
  cases eligible ys ok f <;> simp

theorem sameIff (v : Uniform E ys ok f fine) :
    same xs ys ok f fine c cap=true ↔ Pass E xs ok f fine c cap := by
  unfold same Pass
  rw [beq_iff_eq,← v c cap]
  cases t : scan xs ok f c fine cap with
  | none => simp
  | some b =>
    have h : scan ys ok f c fine cap≠none := fun u =>
      refutes (reject t) (zeroTest ((v c cap).mp u))
    cases r : scan ys ok f c fine cap with
    | none => exact (h r).elim
    | some => simp

#print axioms key
#print axioms distinctKeys
#print axioms length
#print axioms sameIff
end ViewProbes
end Cache

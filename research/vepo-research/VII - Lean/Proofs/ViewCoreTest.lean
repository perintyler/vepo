import ViewCoreMinimal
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

variable {vs : List (List (Event X E))}

def checkAdd (ts : List (List (Event X E))) (f : X → K)
    (w : List (Event X E)) (c : Cap K) :=
  fun us => testAny ts us f w c

def diagnose (ts us : List (List (Event X E))) (f : X → K) (w : List (Event X E))
    (c : Cap K) := extract (checkAdd ts f w c) us

theorem monotone (a : w∈ts) : lower (checkAdd ts f w c) := by
  intro x y s
  simp only [checkAdd,ViewFirst.law a]
  exact ViewFirst.restrict (fun _ r => s r)

theorem passed (a : w∈ts) :
    diagnose ts us f w c=none ↔ ViewFirst.Possible (corpus ts) (corpus us) f w c := by
  rw [diagnose,nothing,checkAdd,ViewFirst.law a]

theorem positive (a : w∈ts) (h : diagnose ts us f w c=none) :
    Follows (union (corpus ts) (corpus us))
      (labelAt (corpus ts) f w (chooseDepth ts f w c)) f c (joint ts us f w c) := by
  exact (ViewShared.fixed a).mp (nothing.mp h)

theorem negative (a : w∈ts) (h : diagnose ts us f w c=some vs) :
    vs.Sublist us ∧ vs.Nodup ∧ vs.length≤c.entries+1 ∧
    ¬ViewFirst.Possible (corpus ts) (corpus vs) f w c ∧
    ∀ zs, zs⊆vs → ¬ViewFirst.Possible (corpus ts) (corpus zs) f w c → vs⊆zs := by
  obtain ⟨r,n,b,v⟩ := certificate (monotone a) h
  have eq (ys) : checkAdd ts f w c ys=false ↔
      ¬ViewFirst.Possible (corpus ts) (corpus ys) f w c := by
    simp [checkAdd,← ViewFirst.law a]
  simp only [eq] at b v
  obtain ⟨ys,m,k,z⟩ := ViewBatch.failure a b
  have s := v ys (fun _ j => m _ j) z
  exact ⟨r,n,Nat.le_trans (n.length_le_of_subset s) k,b,v⟩

theorem emptyResult (a : w∈ts) :
    diagnose ts us f w c=some [] ↔ ¬∃ d, Base (corpus ts) f (fun _ => id) c d := by
  have e : ViewFirst.Possible (corpus ts) (corpus []) f w c ↔
      ∃ d, Base (corpus ts) f (fun _ => id) c d := exists_congr fun _ => nilLaw a
  rw [← e]
  constructor
  · exact fun h => (negative a h).2.2.2.1
  intro b
  cases z : diagnose ts us f w c with
  | none =>
    have v := (passed a).mp z
    exact (b (ViewFirst.restrict (fun _ h => by cases h) v)).elim
  | some vs =>
    have t := (negative a z).2.2.2.2 [] (List.nil_subset _) b
    have r : vs=[] := List.eq_nil_iff_forall_not_mem.mpr fun _ h => nomatch t h
    rw [r]

#print axioms monotone
#print axioms passed
#print axioms positive
#print axioms negative
#print axioms emptyResult
end ViewCore
end Cache

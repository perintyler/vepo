import ViewFirstUnion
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

omit [DecidableEq K] [DecidableEq E] in
theorem nilLaw (a : w∈ts) :
    Can (corpus ts) (corpus []) f (fun _ => id) w c d ↔ Base (corpus ts) f (fun _ => id) c d := by
  apply exists_congr
  intro u
  apply bypass (fun _ m => .inl m) ⟨w,a,rfl⟩
  rintro q x y (m|m) _
  · exact m
  cases m

def chooseDepth (ts : List (List (Event X E))) (f : X → K) (w : List (Event X E))
    (c : Cap K) := firstDepth ts [] f w c

theorem picked (a : w∈ts) (b : Base (corpus ts) f (fun _ => id) c n) :
    First (corpus ts) f c (chooseDepth ts f w c) := by
  have t := earliest a ((nilLaw a).mpr b)
  exact ⟨(nilLaw a).mp ((ViewInterval.correct a).mp t.1),
    fun _ r => (earliest a ((nilLaw a).mpr r)).2⟩

def testAny (ts us : List (List (Event X E))) (f : X → K) (w : List (Event X E))
    (c : Cap K) := accepts ts us f w c (chooseDepth ts f w c)

theorem law (a : w∈ts) :
    testAny ts us f w c=true ↔ Possible (corpus ts) (corpus us) f w c := by
  rw [testAny,ViewInterval.correct a]
  refine ⟨fun p => ⟨_,p⟩,?_⟩
  rintro ⟨n,h⟩
  exact (firstLaw (L:=corpus ts) a (picked a (ViewInterval.necessary a h).1)).mp ⟨n,h⟩

theorem hitTest (a : w∈ts) (b : Base (corpus ts) f (fun _ => id) c n)
    (h : chooseDepth ts f w c=d+1) :
    testAny ts us f w c=marks ts us f (d+1) := by
  have r := picked a b
  rw [h] at r
  apply Bool.eq_iff_iff.mpr
  rw [law a,ViewIndex.check]
  exact positiveLaw a r

#print axioms nilLaw
#print axioms picked
#print axioms law
#print axioms hitTest
end ViewFirst
end Cache

import Trace
namespace Trace
variable {I V R O : Type} {x : Input I V} {m : Observer I V R O}
abbrev Tester (I V : Type) := Observer I V Bool Bool

def Checks (legal : Input I V → Prop) (x : Input I V) (m : Observer I V R O)
    (t : Tester I V) :=
  ∀ y, legal y → (output y t = true ↔ log x m = log y m)

variable {legal : Input I V → Prop} {t : Tester I V}

theorem accepting (lx : legal x) (ok : Checks legal x m t) :
    Cert legal x m (fun i => i ∈ reads x t) := by
  intro y a e
  apply (ok y a).mp
  rw [← verdict (replay (m:=t) e)]
  exact (ok x lx).mpr rfl

/-- Ordinary fallback compares each response to the anchor response. -/
def compareTrace [DecidableEq R] (x : Input I V) : Observer I V R O → Tester I V
  | .done _ => .done true
  | .ask i f k => .ask i (fun v => decide (f (x i) = f v))
      (fun b => if b then compareTrace x (k (f (x i))) else .done false)

theorem comparison [DecidableEq R] (y : Input I V) :
    output y (compareTrace x m) = true ↔ log x m = log y m := by
  induction m with
  | done => simp [compareTrace,log,output]
  | ask i f k ih =>
    by_cases e : f (x i) = f (y i)
    · simp [compareTrace,log,output,← e,ih]
    · simp [compareTrace,log,output,e]

def fast [DecidableEq V] (x : Input I V) (fallback : Tester I V) : List I → Tester I V
  | [] => .done true
  | i::is => .ask i (fun v => decide (x i=v))
      (fun b => if b then fast x fallback is else fallback)

theorem fastReads [DecidableEq V] (is : List I) :
    reads x (fast x t is) = is := by
  induction is <;> simp_all [fast,reads]

theorem fastResult [DecidableEq V] (y : Input I V) (is : List I) :
    output y (fast x t is) = true ↔ (∀ i ∈ is, x i=y i) ∨ output y t = true := by
  induction is with
  | nil => simp [output,fast]
  | cons i is ih =>
    by_cases e : x i=y i
    · simp [fast,output,e,ih]
    · simp [fast,output,e]

/-- Exact characterization of attainable accepting read lists, with arbitrary
    fallback cost. Matching length need not imply uniform optimality. -/
theorem attainable [DecidableEq R] [DecidableEq V] (lx : legal x) (is : List I) :
    (∃ test, Checks legal x m test ∧ reads x test = is) ↔
      Cert legal x m (fun i => i ∈ is) := by
  constructor
  · rintro ⟨test,ok,rfl⟩
    exact accepting lx ok
  · intro c
    refine ⟨fast x (compareTrace x m) is,fun y a => ?_,fastReads _⟩
    rw [fastResult,comparison]
    exact ⟨fun h => h.elim (c y a) id,Or.inr⟩

namespace Controls

def tied (x : Input Bool Bool) := x false = x true
def zero : Input Bool Bool := fun _ => false
def one : Input Bool Bool := fun _ => true

def equality : Observer Bool Bool Bool Bool :=
  .ask false id (fun a => .ask true id (fun b => .done (a == b)))

theorem tie :
    output zero equality = output one equality ∧ log zero equality ≠ log one equality ∧
    (∀ i, Cert tied zero equality (fun j => j=i)) ∧
    ¬ ∃ s, Least tied zero equality s := by
  have c : ∀ i, Cert tied zero equality (fun j => j=i) := by
    intro i y legal h
    have e := h i rfl
    unfold tied at legal
    cases i <;> simp [zero] at e <;> simp [log,equality,zero,e,legal] <;> grind
  refine ⟨rfl,by decide,c,?_⟩
  rintro ⟨s,cert,l⟩
  have eq := cert one rfl (by
    intro i m
    have a : i=false := l _ (c false) i m
    have b : i=true := l _ (c true) i m
    simp [a] at b)
  contradiction

/-- Checking just the first read misses a later, finer classifier. -/
def retry : Observer Unit Nat Nat Nat :=
  .ask () (fun n => n % 2) (fun _ => .ask () (fun n => n / 2) (fun n => .done n))

example : log (fun _ => 2) retry = [0,1] := by decide
example : log (fun _ => 4) retry = [0,2] := by decide
#eval log (fun _ => 2) retry
#eval log (fun _ => 4) retry
#eval reads zero (fast zero (compareTrace zero equality) [true])
#print axioms tie
end Controls

#print axioms accepting
#print axioms comparison
#print axioms attainable
end Trace

import Std
namespace Trace
variable {I V R O : Type}
abbrev Input (I V : Type) := I → V

/-- Deterministic well-founded observer with dependent query choices. -/
inductive Observer (I V R O : Type)
  | done (value : O)
  | ask (site : I) (classify : V → R) (next : R → Observer I V R O)

def log (x : Input I V) : Observer I V R O → List R
  | .done _ => []
  | .ask i f k => f (x i) :: log x (k (f (x i)))

def output (x : Input I V) : Observer I V R O → O
  | .done o => o
  | .ask i f k => output x (k (f (x i)))

def reads (x : Input I V) : Observer I V R O → List I
  | .done _ => []
  | .ask i f k => i :: reads x (k (f (x i)))

/-- Intersect all constraints along the anchor path, including retries. -/
def cell (x : Input I V) (i : I) (v : V) : Observer I V R O → Prop
  | .done _ => True
  | .ask j f k => (i=j → f (x j) = f v) ∧ cell x i v (k (f (x j)))

variable {x y : Input I V} {m : Observer I V R O}

theorem product : log x m = log y m ↔ ∀ i, cell x i (y i) m := by
  induction m with
  | done => simp [log,cell]
  | ask j f k ih =>
    simp only [log,List.cons.injEq,cell]
    constructor
    · rintro ⟨e,h⟩ i
      rw [← e] at h
      exact ⟨fun eq => by subst i; exact e,(ih _).mp h i⟩
    · intro h
      have e := (h j).1 rfl
      refine ⟨e,?_⟩
      rw [← e]
      exact (ih _).mpr fun i => (h i).2

theorem verdict (h : log x m = log y m) : output x m = output y m := by
  induction m with
  | done => rfl
  | ask j f k ih =>
    obtain ⟨e,t⟩ := List.cons.inj h
    simp only [output,← e]
    rw [← e] at t
    exact ih _ t

theorem sameReads (h : log x m = log y m) : reads x m = reads y m := by
  induction m with
  | done => rfl
  | ask j f k ih =>
    obtain ⟨e,t⟩ := List.cons.inj h
    simp only [reads,← e]
    rw [← e] at t
    exact congrArg (j :: ·) (ih _ t)

theorem replay (h : ∀ i ∈ reads x m, x i = y i) : log x m = log y m := by
  induction m with
  | done => rfl
  | ask j f k ih =>
    rw [reads,List.forall_mem_cons] at h
    simp only [log,← h.1]
    exact congrArg (_ :: ·) (ih _ h.2)

def Cert (legal : Input I V → Prop) (x : Input I V) (m : Observer I V R O)
    (s : I → Prop) :=
  ∀ y, legal y → (∀ i, s i → x i = y i) → log x m = log y m

def Local (legal : Input I V → Prop) (x : Input I V) (m : Observer I V R O)
    (i : I) :=
  ∃ y, legal y ∧ (∀ j, j ≠ i → x j = y j) ∧ log x m ≠ log y m

def Least (legal : Input I V → Prop) (x : Input I V) (m : Observer I V R O)
    (s : I → Prop) :=
  Cert legal x m s ∧ ∀ t, Cert legal x m t → ∀ i, s i → t i

variable {legal : Input I V → Prop} {s : I → Prop} {i : I}

theorem hitting :
    Cert legal x m s ↔ ∀ y, legal y → log x m ≠ log y m →
      ∃ i, s i ∧ x i ≠ y i := by
  constructor
  · intro h y a e
    apply Classical.byContradiction
    intro no
    exact e (h y a (fun j b => Classical.byContradiction (fun d => no ⟨j,b,d⟩)))
  · intro h y a e
    apply Classical.byContradiction
    intro no
    obtain ⟨j,b,d⟩ := h y a no
    exact d (e j b)

theorem forced :
    Local legal x m i ↔ ∀ s, Cert legal x m s → s i := by
  constructor
  · rintro ⟨y,a,e,d⟩ t h
    apply Classical.byContradiction
    intro no
    exact d (h y a (fun j b => e j (fun eq => no (eq ▸ b))))
  · intro h
    apply Classical.byContradiction
    intro no
    apply h (fun j => j ≠ i) _ rfl
    exact fun y a e => Classical.byContradiction (fun d => no ⟨y,a,e,d⟩)

theorem leastIff :
    (∃ t, Least legal x m t) ↔ Cert legal x m (Local legal x m) := by
  constructor
  · rintro ⟨t,c,l⟩ y a e
    exact c y a (fun j b => e j (forced.mpr fun u h => l u h j b))
  · exact fun c => ⟨_,c,fun _ h _ b => forced.mp b _ h⟩

def Replaceable (legal : Input I V → Prop) (x : Input I V) :=
  ∀ y, legal y → ∀ i, ∃ z, legal z ∧ z i = y i ∧ ∀ j, j ≠ i → x j = z j

def Active (legal : Input I V → Prop) (x : Input I V) (m : Observer I V R O)
    (i : I) := ∃ y, legal y ∧ ¬ cell x i (y i) m

theorem leastActive (p : Replaceable legal x) : Least legal x m (Active legal x m) := by
  constructor
  · intro y a e
    apply product.mpr
    intro j
    apply Classical.byContradiction
    intro no
    have h := e j ⟨y,a,no⟩
    rw [← h] at no
    exact no (product.mp (rfl : log x m = log x m) j)
  · rintro t c j ⟨y,a,no⟩
    obtain ⟨z,b,e,d⟩ := p y a j
    apply (forced (legal:=legal) (x:=x) (m:=m)).mp _ _ c
    exact ⟨z,b,d,fun h => no (by rw [← e]; exact product.mp h _)⟩

/-- Uniformity over observers forces the local replacement property.
    A single equality test suffices to refute it. -/
theorem universal (lx : legal x) :
    Replaceable legal x ↔ ∀ t : Observer I V Bool Unit, ∃ s, Least legal x t s := by
  classical
  refine ⟨fun p _ => ⟨_,leastActive p⟩,?_⟩
  intro h y a j
  by_cases eq : x j = y j
  · exact ⟨x,lx,eq,fun _ _ => rfl⟩
  let t : Observer I V Bool Unit := .ask j (fun v => decide (v = y j)) (fun _ => .done ())
  have c := leastIff.mp (h t)
  have d : log x t ≠ log y t := by simp [t,log,eq]
  obtain ⟨i,⟨z,b,f,l⟩,ne⟩ := hitting.mp c y a d
  have ij : i=j := by
    apply Classical.byContradiction
    intro e
    exact l (by simp [t,log,f j (Ne.symm e)])
  subst i
  refine ⟨z,b,?_,f⟩
  simpa [t,log,eq] using l

#print axioms product
#print axioms verdict
#print axioms sameReads
#print axioms hitting
#print axioms forced
#print axioms leastIff
#print axioms leastActive
#print axioms universal
end Trace

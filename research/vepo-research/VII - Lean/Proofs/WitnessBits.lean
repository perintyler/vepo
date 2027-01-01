import ResidentLaw
namespace Resident.Trap
open Trace

abbrev Row := Fin 4
abbrev State := Input Row (Bool × Bool)
abbrev Test := Observer Row (Bool × Bool) Bool Unit
def zero : State := fun _ => (false,false)

/-- Rows a,b,c,d are numbered 0,1,2,3. At the anchor either b or both
    c,d certify the first bit of b. The second bit stays independent. -/
def legal (y : State) :=
  (y 2).1 = false → (y 3).1 = false → (y 1).1 = false

def see (r : Row) : Test := .ask r Prod.fst (fun _ => .done ())
def tests (q : Fin 4) : Test :=
  if q = 0 then see 0 else if q = 1 then see 1 else if q = 2 then
    .ask 2 Prod.fst (fun _ => see 3)
  else .ask 1 Prod.snd (fun _ => .done ())

def valid (q : Fin 4) (s : Bag Row) := Cert legal zero (tests q) s

theorem shape (s : Bag Row) :
    (valid 0 s ↔ s 0) ∧ (valid 1 s ↔ s 1 ∨ s 2 ∧ s 3) ∧
    (valid 2 s ↔ s 2 ∧ s 3) ∧ (valid 3 s ↔ s 1) := by
  have changeOne (i : Row) (h : ¬ s i) (x : Bool × Bool) :
      ∀ j, s j → zero j = (if j = i then x else zero j) := by
    intro j m
    exact (ite_eq_right (show j ≠ i from fun e => h (e ▸ m))).symm
  have alone (q i : Fin 4) (x : Bool × Bool)
      (l : legal (fun j => if j=i then x else zero j))
      (diff : log zero (tests q) ≠ log (fun j => if j=i then x else zero j) (tests q)) :
      valid q s → s i := by
    intro v
    exact Classical.byContradiction (fun h => diff (v _ l (changeOne _ h _)))
  have hit (v : valid 1 s) (h : ¬ s 1) (i : Row) (l : i=2 ∨ i=3) : s i := by
    let y : State := fun j => if j=1 ∨ j=i then (true,false) else zero j
    have a : legal y := by rcases l with rfl|rfl <;> simp [legal,y]
    apply Classical.byContradiction
    intro no
    have e := v y a (by
      intro j m
      have u : j ≠ 1 := fun e => h (e ▸ m)
      have b : j ≠ i := fun e => no (e ▸ m)
      simp [y,u,b])
    simp [log,tests,see,zero,y] at e
  refine ⟨⟨alone 0 0 (true,false) ?_ ?_,?_⟩,⟨?_,?_⟩,
    ⟨fun v => ⟨alone 2 2 (true,false) ?_ ?_ v,alone 2 3 (true,false) ?_ ?_ v⟩,?_⟩,
    ⟨alone 3 1 (false,true) ?_ ?_,?_⟩⟩
  · simp [legal,zero]
  · simp [log,tests,see,zero]
  · intro m y _ e
    simp [log,tests,see,← e 0 m]
  · intro v
    exact Classical.or_iff_not_imp_left.mpr (fun h => ⟨hit v h 2 (.inl rfl),hit v h 3 (.inr rfl)⟩)
  · intro m y a e
    rcases m with m|⟨u,w⟩
    · simp [log,tests,see,← e 1 m]
    · have t := a (by rw [← e 2 u]; rfl) (by rw [← e 3 w]; rfl)
      simp [log,tests,see,zero,t]
  · simp [legal,zero]
  · simp [log,tests,see,zero]
  · simp [legal,zero]
  · simp [log,tests,see,zero]
  · rintro ⟨u,w⟩ y _ e
    simp [log,tests,see,← e 2 u,← e 3 w]
  · simp [legal,zero]
  · simp [log,tests,zero]
  · intro m y _ e
    simp [log,tests,← e 1 m]

#print axioms shape
end Resident.Trap

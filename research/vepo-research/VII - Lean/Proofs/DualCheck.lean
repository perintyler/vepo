import DualBound
namespace Counts
namespace Dual
variable {α : Type} {x : α} {xs : List α} {ps : System α} {p q : Rule α} {ys zs : List Nat}
variable {k : Nat}

def verify (xs : List α) (ys : List Nat) (ps : System α) :=
  ps.all fun p => decide ((p.demand : Int) ≤ dot p.coeff xs ys)

theorem verifyLaw : verify xs ys ps = true ↔ Solves xs ys ps := by
  simp [verify,Solves,Holds]

def check (xs : List α) (ps : System α) (feasible : Bool) (ys : List Nat) : Bool :=
  if feasible then verify xs ys ps else verify ps ys (dual xs)

theorem decides {b : Bool} :
    (∃ ys, check xs ps b ys = true) ↔ ((solve xs ps).isSome = b) := by
  cases b with
  | true => simp [check,verifyLaw,exactLaw]
  | false =>
    simp only [check,Bool.false_eq_true,↓reduceIte,verifyLaw,farkas,← exactLaw]
    simp

def Small (xs : List α) (ps : System α) (b : Bool) (k : Nat) (ys : List Nat) :=
  if b then Exterior.Packing.Compact xs ps k ys else Brief xs ps k ys

theorem bounded {b : Bool} (a : Short.Fits xs k ps) (l : 1≤k) :
    (solve xs ps).isSome = b ↔
    ∃ ys, check xs ps b ys = true ∧ Small xs ps b k ys := by
  rw [← decides]
  refine ⟨?_,fun ⟨ys,h,_⟩ => ⟨ys,h⟩⟩
  cases b <;> simp only [check,Small,Bool.false_eq_true,↓reduceIte,verifyLaw]
  · rintro ⟨ys,h⟩
    exact short (fun p m => (a p m).2) l h
  rintro ⟨ys,h⟩
  exact Exterior.Packing.sparse h a l

def find (xs : List α) (ps : System α) (b : Bool) :=
  if b then solve xs ps else solve ps (dual xs)

theorem decoder {b : Bool} :
    find xs ps b = some ys → check xs ps b ys = true := by
  cases b <;> simp only [find,check,Bool.false_eq_true,↓reduceIte,verifyLaw] <;>
    exact fun e => (sound e).1

theorem availability (b : Bool) :
    (find xs ps b).isSome = true ↔ (solve xs ps).isSome=b := by
  rw [← decides]
  cases b <;> simp [find,check,verifyLaw,exactLaw]

#print axioms decides
#print axioms bounded
#print axioms availability
end Dual
end Counts

import CopyExpand
namespace CutModel
namespace Transport
open Allocation

def decideBudget (vs : List Nat) (es : List Lot) (v : Volume) :=
  test vs (expand es) (left es v) (right es v)

def domain (vs : List Nat) (es : List Lot) :=
  ∀ e∈es, good e ∧ e.i∈vs ∧ e.j∈vs

theorem ports (vs : List Nat) (es : List Lot) (h : domain vs es) :
    covers vs (expand es) := by
  induction es with
  | nil => simp [expand,covers]
  | cons e es ih =>
    intro p m
    have d := (h e (by simp)).2
    simp only [expand,List.mem_cons] at m
    rcases m with rfl|rfl|m
    · exact d
    · exact And.symm d
    exact ih (fun _ g => h _ (by simp [g])) p m

theorem absent (vs : List Nat) (es : List Lot) (h : domain vs es) (i : Nat)
    (a : i∉vs) (f : Lot → Int) : aggregate f es i=0 := by
  induction es with
  | nil => rfl
  | cons e es ih =>
    have d := (h e (by simp)).2
    have x : i≠e.i := by rintro rfl;exact a d.1
    have y : i≠e.j := by rintro rfl;exact a d.2
    simp [aggregate,amount,x,y,ih (fun _ g => h _ (by simp [g]))]

theorem singleCut (vs : List Nat) (es : List Lot) (v : Volume)
    (a : vs.Nodup) (h : domain vs es) (c : ∀ i, i∉vs → v i=0) :
    (∃ bs, documents es v bs) ↔ 0≤(decideBudget vs es v).margin := by
  have g : ∀ e∈es, good e := fun e m => (h e m).1
  rw [documentLaw es v g,← expandLaw es _ _ g]
  apply splitLaw vs _ _ _ a (ports vs es h)
  intro i m
  simp [left,right,absent vs es h i m,c i m]

#print axioms singleCut
end Transport
end CutModel

import CopyCompiler
namespace CutModel
namespace Copies
open Records Alignment

def bill (ts : List Word) (a b : Bool) : Int :=
  (ts.map (fun t => (dist t (text a b) : Int))).sum

def relative (f : Table) : Code :=
  (f false true-f false false,f true false-f false false,f true true-f false false)

def realizes (ts : List Word) (f : Table) :=
  ∃ c : Int, ∀ a b, bill ts a b=c+f a b

theorem normalized (ts : List Word) : total ts=relative (bill ts) := by
  induction ts with
  | nil => rfl
  | cons t ts ih =>
    rw [total,ih]
    simp only [relative,bill,rowPrice,plus,List.map_cons,List.sum_cons,Prod.mk.injEq]
    omega

theorem shift (ts : List Word) (f : Table) : realizes ts f ↔ total ts=relative f := by
  rw [normalized]
  simp only [realizes,relative,Prod.mk.injEq]
  constructor
  · rintro ⟨c,e⟩
    simp only [e]
    omega
  intro h
  exact ⟨bill ts false false-f false false,fun a b => by cases a <;> cases b <;> omega⟩

theorem quota (n : Nat) (f : Table) :
    (∃ ts : List Word, ts.length=n ∧ realizes ts f) ↔ even (relative f) ∧ cost (relative f)≤n := by
  simp only [shift]
  exact tableLaw ..

#print axioms quota
end Copies
end CutModel

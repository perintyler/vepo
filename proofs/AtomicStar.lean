import AtomicProduct
namespace Envelope
namespace Atomic
open Edits Winners Duel.Data
variable {T U V A : Table} {ids ts s : Word} {k j x : Nat} {p : Nat → Prop}

def trio : Word := [0,1,2]
def star (b : Bool) : Table := fun i j =>
  if j=0 then some (if b then (if i=3 then 2 else 4) else 3)
  else if j=1 then some (if i=3 then 1 else 5)
  else if j=2 then some (if i=3 then 5 else 1)
  else none

def sides : Word → Nat × Nat
  | [] => (0,0)
  | x::w => if x=3 then ((sides w).1+1,(sides w).2)
    else ((sides w).1,(sides w).2+1)

def score (w : Word) (a b : Nat) := (sides w).1*a + (sides w).2*b

variable {n a b : Nat} {u v : Bool} {w : Word}

theorem calcSum (h : ∀ i, T i j = some (if i=3 then a else b)) (m : j ∈ trio)
    (o : Over (visible ids) w) : Sum (row ids trio T) w j n ↔ n = score w a b := by
  induction w generalizing n with
  | nil => simp [score,sides,Sum]
  | cons i w ih =>
    have t : Over (visible ids) w := fun x l => o x (by simp [l])
    have r : i ∈ ids := o _ (by simp)
    simp only [Sum,ih t,row,Duel.Data.restrict,r,m,↓reduceIte,h,true_and]
    by_cases z : i=3 <;> simp [z,score,sides,Nat.add_mul] <;> omega

theorem moving (o : Over (visible ids) w) :
    Sum (row ids trio (star u)) w 0 n ↔ n = score w (if u then 2 else 3) (if u then 4 else 3) :=
  calcSum (fun i => by cases u <;> simp [star]) (by decide) o

theorem beats (o : Over (visible ids) w) :
    Improves (row ids trio (star u)) (row ids trio (star v)) w := by
  intro c n t
  by_cases z : c=0
  · subst c
    have h := (moving o).mp t
    by_cases a : (sides w).2 < (sides w).1
    · refine ⟨1,score w 1 5,(calcSum (a:=1) (b:=5) (fun _ => by simp [star]) (by decide) o).mpr rfl,?_⟩
      unfold Before score at *
      cases u <;> simp at h <;> omega
    by_cases b : (sides w).1 < (sides w).2
    · refine ⟨2,score w 5 1,(calcSum (a:=5) (b:=1) (fun _ => by simp [star]) (by decide) o).mpr rfl,?_⟩
      unfold Before score at *
      cases u <;> simp at h <;> omega
    refine ⟨0,n,(moving o).mpr ?_,Or.inr ⟨rfl,Nat.le_refl _⟩⟩
    unfold score at *
    cases u <;> cases v <;> simp at * <;> omega
  exact ⟨c,n,(Cells.sameSum (fun _ _ => by simp [row,Duel.Data.restrict,star,z])).mp t,
    Or.inr ⟨rfl,Nat.le_refl _⟩⟩

theorem twins (ids : Word) : Edits.Same ids trio (star false) (star true) := by
  apply law.mpr
  constructor
  · intro i j _ _
    by_cases e : j=0
    · simp [Reach,row,Duel.Data.restrict,star,e]
    simp [Reach,row,Duel.Data.restrict,star,e]
  intro w o _ _ _
  exact ⟨transfer (beats o) (beats o),transfer (beats o) (beats o)⟩

#print axioms twins
end Atomic
end Envelope

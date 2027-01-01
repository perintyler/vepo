import PriceCell
namespace Envelope
namespace Prices
open Copies MaxKey Residual
variable {I : Nat → Prop} {H G : Row} {u v w r t : Word} {i j d n : Nat}

open Atomic Winners Edits Duel.Data
def tight (b : Bool) : Table := fun x j =>
  if j=0 then some (if x=3 then (if b then 3 else 2) else (if b then 2 else 3))
  else if j=1 then some (if x=3 then 1 else 4)
  else if j=2 then some (if x=3 then 4 else 1)
  else none

abbrev model (b : Bool) := row [3,4] trio (tight b)
abbrev inputs := Duel.Data.visible [3,4]

theorem tilt {b c : Bool} (o : Over inputs w) : Improves (model b) (model c) w := by
  intro j n s
  by_cases f : j=0
  · subst j
    have z := (calcSum (a:=if b then 3 else 2) (b:=if b then 2 else 3)
      (fun _ => by simp [tight]) (by decide) o).mp s
    by_cases l : (sides w).1 > (sides w).2
    · refine ⟨1,score w 1 4,(calcSum (a:=1) (b:=4) (fun _ => by simp [tight]) (by decide) o).mpr rfl,
        Or.inl ?_⟩
      unfold score at *
      cases b <;> simp at z <;> omega
    by_cases r : (sides w).1 < (sides w).2
    · refine ⟨2,score w 4 1,(calcSum (a:=4) (b:=1) (fun _ => by simp [tight]) (by decide) o).mpr rfl,
        Or.inl ?_⟩
      unfold score at *
      cases b <;> simp at z <;> omega
    refine ⟨0,n,(calcSum (a:=if c then 3 else 2) (b:=if c then 2 else 3)
      (fun _ => by simp [tight]) (by decide) o).mpr ?_,Or.inr ⟨rfl,Nat.le_refl _⟩⟩
    unfold score at *
    cases b <;> cases c <;> simp at * <;> omega
  exact ⟨j,n,(Cells.sameSum (fun _ _ => by simp [model,row,Duel.Data.restrict,tight,f])).mp s,
    Or.inr ⟨rfl,Nat.le_refl _⟩⟩

theorem tightSame : Edits.Same [3,4] trio (tight false) (tight true) := by
  apply law.mpr
  constructor
  · intro x j _ e
    simp [Duel.Data.visible] at e
    rcases e with rfl|rfl <;> simp [Reach,row,Duel.Data.restrict,trio]
  intro w o _ _ _
  exact ⟨transfer (tilt o) (tilt o),transfer (tilt o) (tilt o)⟩

theorem sharp :
    Cells.Used inputs (model false) 3 0 ∧
    dist (model false) 3 0 = 2 ∧ dist (model true) 3 0 = 3 ∧
    ∀ j, Cells.Used inputs (model false) 3 j →
      1 ≤ dist (model false) 3 j ∧ dist (model false) 3 j ≤ 4 := by
  have p : Best (model false) [3,4] 0 5 := by
    constructor
    · simp [Sum,model,row,Duel.Data.restrict,trio,tight]
    intro c n s
    simp [Sum,model,row,Duel.Data.restrict,trio,tight] at s
    unfold Before
    grind
  have z : Cells.Used inputs (model false) 3 0 :=
    ⟨[3,4],by simp [Over,inputs,Duel.Data.visible],by simp,by decide,_,p⟩
  have t := (shortest (Cells.reached z)).1
  have u := (shortest (Cells.reached ((Cells.invariant (law.mp tightSame).2).mp z))).1
  simp [model,row,Duel.Data.restrict,trio,tight] at t u
  refine ⟨z,t.symm,u.symm,fun j m => ?_⟩
  have h := (shortest (Cells.reached m)).1
  simp [model,row,Duel.Data.restrict,trio,tight] at h
  rcases h.1 with rfl|rfl|rfl <;> simp at h <;> simp [model,trio,← h]

#print axioms tightSame
#print axioms sharp
end Prices
end Envelope

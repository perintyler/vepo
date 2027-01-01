import QuotientState
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

namespace Geometry
open Duel.Data
variable {ids : Word} {T U : Winners.Table}
namespace Fixed
variable {k : Nat}
variable {z : Nat}

namespace Jump
variable {bD : Bool} {V : Winners.Table}

def Demand (bD : Bool) (r : Request) :=
  ∃ E, Pair r E ∧ Mode bD (union E (H r))

def demand (bD : Bool) (r : Request) := if bD then acyclic r else possible r

theorem demandLaw {r : Request} : demand bD r=true ↔ Demand bD r := by
  cases bD <;> simp [demand,acyclicLaw,possibleLaw,Demand,Mode]

def Insert (ids : Word) (B : Nat) (bD : Bool) (T U : Winners.Table) :=
  Edits.Same ids (List.range B) T U ∧ ∃ x y, Demand bD ⟨ids,B,T,U,[(x,y)]⟩

def insertTest (ids : Word) (B : Nat) (bD : Bool) (T U : Winners.Table) :=
  Guarded.run Guarded.localQuery ids (List.range B) (List.range B) T U &&
    (List.range B).any fun x => (List.range B).any fun y =>
      demand bD ⟨ids,B,T,U,[(x,y)]⟩

theorem insertLaw : insertTest ids B bD T U=true ↔ Insert ids B bD T U := by
  simp only [insertTest,Bool.and_eq_true,Guarded.localLaw,List.any_eq_true,List.mem_range,
    demandLaw,Insert,Edits.Same]
  apply and_congr_right
  intro _
  refine ⟨fun ⟨x,_,y,_,h⟩ => ⟨x,y,h⟩,?_⟩
  rintro ⟨x,y,E,h,g⟩
  have v : Allowed ids B U x y := (required h).1.2.2 x y (by simp [H])
  exact ⟨x,v.1,y,v.2.1,_,h,g⟩

theorem realizesStep (h : Insert ids B bD T U) :
    ∃ E F, State ids B bD T E ∧ State ids B bD U F ∧
    Toggles (visible ids) B (Mode bD) E F := by
  obtain ⟨s,x,y,E,⟨a,t,u⟩,g⟩ := h
  let R : Request := ⟨ids,B,T,U,[(x,y)]⟩
  let F := union E (H R)
  have v : Mode bD E := fun w i n p => g w i n (subset p (fun _ _ e => Or.inl e))
  have h : ∀ i j, F i j ↔ E i j ∨ (i=x ∧ j=y) := by simp [F,union,H,R]
  refine ⟨E,F,⟨a,v⟩,⟨t,g⟩,.move (y:=x) (z:=y) a.1 t.1 v g ?_ ?_ ?_
    ((observer a t).mp s)⟩
  · intro e
    have d : F x y := (h x y).mpr (.inr ⟨rfl,rfl⟩)
    exact u x y (show E x y by rw [e];exact d) (by simp [H])
  · intro i n j
    simp [h,n]
  intro j n
  simp [h,n]

#print axioms insertLaw
#print axioms realizesStep
end Jump
end Fixed
end Geometry
end Rewire
end Envelope

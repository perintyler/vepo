import RepairRows
namespace Shared
namespace Schedule
namespace Repair
open Profiles.Linear Deficit
open scoped Classical
variable {X S : Type} {fs gs : List (Feature X)} {p q t : X → Prop} {x : X} {xs : List X} {k : Nat}

theorem oneMissing {Y : Type} {h : Y → X} (x : X)
    (u : ∀ y, y≠x → ∃ z, h z=y) (fs : List (Feature X)) : loss h fs≤1 := by
  let a := test (atom x)
  have l : covers (a::fs) [a] := includeAll (by simp)
  have e : loss h (a::fs)=loss h [a] := by
    apply (equality l).mpr
    intro f _ v
    have j : f=(fun y => f x*a y) := by
      funext y
      by_cases m : y=x
      · subst y;simp [a,test,atom,bit,Rat.mul_one]
      obtain ⟨z,rfl⟩ := u y m
      simp [v,a,test,atom,bit,m,Rat.mul_zero]
    rw [j]
    exact .scale _ (.feature List.mem_cons_self)
  have b := grow h (show covers (a::fs) fs from
    includeAll (fun _ n => List.mem_cons_of_mem _ n))
  rw [e] at b
  exact Nat.le_trans b (Nat.le_trans (Nat.sub_le _ _) (choiceLaw [a]).2.2.2)

def insertRow (p : X → Prop) (x : X) (y : X) := p y ∨ y=x

theorem upper (p : X → Prop) (x : X) (fs : List (Feature X)) :
    onRows (insertRow p x) fs≤onRows p fs+1 := by
  let t := insertRow p x
  let i := fun z : Subtype p => (⟨z.val,Or.inl z.property⟩ : Subtype t)
  let j := fun z : Subtype t => z.val
  have b := oneMissing (h:=i) (⟨x,Or.inr rfl⟩ : Subtype t) (by
    rintro ⟨y,m⟩ w
    exact ⟨⟨y,m.resolve_right (fun e => w (Subtype.ext e))⟩,rfl⟩) (imageCols j fs)
  have e : imageCols (fun z : Subtype p => z.val) fs=imageCols i (imageCols j fs) := by
    simp only [imageCols,List.map_map];rfl
  unfold loss at b
  unfold onRows
  rw [e]
  change rank (imageCols j fs)≤_
  omega

#print axioms upper
end Repair
end Schedule
end Shared

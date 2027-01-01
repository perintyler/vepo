import RefineGap
namespace Refinement
open Occupancy.Batch
variable {X K G : Type} {f : X → K} {g : X → G} {xs : List X} {bs : List (List X)}

noncomputable def cost (bs : List (List X)) (f : X → K) := add bs (keys f)
def Even (bs : List (List X)) (f : X → K) (g : X → G) :=
  cost bs (pair f g)=cost bs f

theorem excess (bs : List (List X)) (f : X → K) (g : X → G) :
    cost bs (pair f g)-cost bs f=add bs (gap f g) := (addSub _ _ _).symm

theorem lower {a : X → Int} (p : ∀ x∈xs, 0≤a x) : 0≤add xs a := by
  induction xs with
  | nil => exact Int.le_refl _
  | cons x xs ih =>
    rw [add]
    exact Int.add_nonneg (p x (by simp)) (ih fun y m => p y (by simp [m]))

theorem zero {a : X → Int} (p : ∀ x∈xs, 0≤a x) :
    add xs a=0 ↔ ∀ x∈xs, a x=0 := by
  induction xs with
  | nil => simp [add]
  | cons x xs ih =>
    rw [add,List.forall_mem_cons]
    have t := p x (by simp)
    have u : ∀ y∈xs, 0≤a y := fun y m => p y (by simp [m])
    have := lower u
    rw [← ih u]
    omega

theorem exactBatches : Even bs f g ↔ ∀ l∈bs, Safe f g l := by
  have h := zero (xs:=bs) (a:=gap f g) (fun _ _ => positive _ _ _)
  simp only [localLaw,← excess] at h
  unfold Even
  rw [← h]; omega

def Together (bs : List (List X)) (x y : X) := ∃ l∈bs, x∈l ∧ y∈l

inductive Linked (bs : List (List X)) (f : X → K) (x : X) : X → Prop where
  | start : Linked bs f x x
  | step {y z} : Linked bs f x y → Together bs y z → f y=f z → Linked bs f x z

def Connected (bs : List (List X)) (f : X → K) (xs : List X) :=
  ∀ x∈xs, ∀ y∈xs, f x=f y → Linked bs f x y

theorem paths : Even bs f g ↔ ∀ x y, Linked bs f x y → g x=g y := by
  rw [exactBatches]
  constructor
  · intro h x y l
    induction l with
    | start => rfl
    | step _ e t ih =>
      obtain ⟨s,b,m,n⟩ := e
      exact ih.trans (h s b _ m _ n t)
  · intro h s b x m y n t
    exact h _ _ (.step .start ⟨_,b,m,n⟩ t)

theorem connectivity : Connected bs f xs ↔ ∀ g : X → Prop, Even bs f g → Safe f g xs := by
  constructor
  · exact fun h g a x m y n t => paths.mp a x y (h x m y n t)
  · intro h x m y n t
    have a : Even bs f (Linked bs f x) := by
      apply exactBatches.mpr
      intro s b u i v j e
      exact propext ⟨fun l => .step l ⟨_,b,i,j⟩ e,fun l => .step l ⟨_,b,j,i⟩ e.symm⟩
    exact (h _ a x m y n t) ▸ Linked.start

#print axioms paths
#print axioms connectivity
end Refinement

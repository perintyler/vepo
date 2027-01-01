import CopyMinimax
namespace CutModel
namespace Transport
open Allocation Records

def onMasks (vs : List Nat) (es : List Lot) (v : Volume) (bs : List (List Word))
    (m : Bits → Prop) (z k : Int) :=
  ∀ x, m x → -k≤objective x es bs-target vs es v x-z ∧
    objective x es bs-target vs es v x-z≤k

theorem restricted (vs : List Nat) (es : List Lot) (v w : Volume) (bs : List (List Word))
    (m : Bits → Prop) (a : vs.Nodup) (h : domain vs es) (p : documents es w bs) :
    (∀ z k, onMasks vs es v bs m z k → distance vs v w≤k) ↔
    (∃ x, m x ∧ gap vs v w x=distance vs v w) ∧
    (∃ y, m y ∧ gap vs v w y= -distance vs v w) := by
  have e (x : Bits) : objective x es bs-target vs es v x=
      gap vs v w x+center vs es v w bs := by
    rw [objectiveLaw vs es w bs a h p x,target,gap,center]
    omega
  constructor
  · intro q
    constructor
    · apply Classical.byContradiction
      intro b
      have r := q (center vs es v w bs-1) (distance vs v w-1)
      apply (show ¬distance vs v w≤distance vs v w-1 by omega)
      apply r
      intro x t
      have u : gap vs v w x≠distance vs v w := fun y => b ⟨x,t,y⟩
      have d := ends vs v w x
      rw [e]
      unfold gap at *
      omega
    apply Classical.byContradiction
    intro b
    have r := q (center vs es v w bs+1) (distance vs v w-1)
    apply (show ¬distance vs v w≤distance vs v w-1 by omega)
    apply r
    intro x t
    have u : gap vs v w x≠ -distance vs v w := fun y => b ⟨x,t,y⟩
    have d := ends vs v w x
    rw [e]
    unfold gap at *
    omega
  rintro ⟨⟨x,i,j⟩,⟨y,l,n⟩⟩ z k r
  have u := r x i
  have f := r y l
  rw [e,j] at u
  rw [e,n] at f
  omega

#print axioms restricted
end Transport
end CutModel

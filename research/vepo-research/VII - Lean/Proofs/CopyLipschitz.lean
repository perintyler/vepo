import CopyRecover
namespace CutModel
namespace Transport
open Allocation

def distance (vs : List Nat) (v w : Volume) :=
  mass (fun i => max (v i-w i) (w i-v i)) allOn vs

theorem upper (vs : List Nat) (v w d f : Volume)
    (h : ∀ i, 0≤d i ∧ 0≤f i) (c : ∀ i, w i-v i≤d i ∧ v i-w i≤f i) :
    distance vs v w≤mass d allOn vs+mass f allOn vs := by
  unfold distance
  induction vs with
  | nil => exact Int.le_refl _
  | cons i is ih =>
    specialize h i
    specialize c i
    simp only [mass,part,allOn,ite_true]
    omega

theorem lipschitz (vs : List Nat) (es : List Lot) (v w : Volume) (x y : Bits) :
    mass (left es w) x vs+mass (right es w) y vs ≤
      mass (left es v) x vs+mass (right es v) y vs+distance vs v w := by
  unfold distance
  induction vs with
  | nil => exact Int.le_refl _
  | cons i is ih =>
    have z :
        part (x i) (left es w i)+part (y i) (right es w i) ≤
        part (x i) (left es v i)+part (y i) (right es v i)+max (v i-w i) (w i-v i) := by
      cases x i <;> cases y i <;> simp [part,left,right] <;> omega
    simp only [mass]
    rw [show ∀ z, part (allOn i) z=z from fun _ => rfl]
    omega

theorem lower (vs : List Nat) (es : List Lot) (v w : Volume) (a : vs.Nodup)
    (h : domain vs es) (p : plan es w) :
    -(decideBudget vs es v).margin≤distance vs v w := by
  have g : ∀ e∈es, good e := fun _ m => (h _ m).1
  have r := (transport g w).mp p
  have u := cuts a (ports vs es h) ((expandLaw _ _ _ g).mpr r)
  let z := decideBudget vs es v
  have e : slack vs (expand es) (left es v) (right es v) z.x z.y=z.margin :=
    (strongest ..).1
  specialize u z.x z.y
  have := lipschitz vs es v w z.x z.y
  unfold slack at e u
  change -z.margin≤_
  omega

#print axioms lower
end Transport
end CutModel

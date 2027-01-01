import MenuMap
namespace Menus
open Shared
variable {X Y Z I J H A B V : Type} {k l n : Nat}

abbrev Route (I J A : Type) := J → A ⊕ I
def applyRoute (r : Route I J A) (x : I → A) (j : J) : A :=
  Sum.elim id x (r j)

def stage (F : Mask (Route I J A)) (x : I → A) (y : J → A) :=
  ∃ r, F r ∧ applyRoute r x=y

def deps (r : Route I J A) : List J → List I
  | [] => []
  | j::js => match r j with
    | .inl _ => deps r js
    | .inr i => i::deps r js

theorem support (r : Route I J A) (js : List J) :
    (deps r js).length≤js.length ∧
    ∀ x y, (∀ i ∈ deps r js, x i=y i) → js.map (applyRoute r x)=js.map (applyRoute r y) := by
  induction js with
  | nil => simp [deps]
  | cons j js ih =>
    obtain ⟨a,b⟩ := ih
    cases h : r j with
    | inl z =>
      simp only [deps,h,List.length_cons,List.map_cons]
      refine ⟨by omega,fun x y e => ?_⟩
      rw [b x y e]
      simp [applyRoute,h]
    | inr i =>
      simp only [deps,h,List.length_cons,List.map_cons]
      refine ⟨by omega,fun x y e => ?_⟩
      rw [b x y (fun k m => e k (by simp [m]))]
      simp [applyRoute,h,e i (by simp)]

theorem routed (F : Mask (Route I J A)) (k : Nat) :
    Pulls (fun _ => True) (Views I A k) (Views J A k) (stage F) := by
  rintro _ ⟨js,b,t,rfl⟩
  apply cylinders.mp
  rintro x _ ⟨_,⟨r,u,rfl⟩,h⟩
  have a := support r js
  exact ⟨_,Nat.le_trans a.1 b,fun y _ e =>
    ⟨_,⟨r,u,rfl⟩,(a.2 x y e).symm.trans h⟩⟩

def Across (F : Family Y) (R T : X → Y → Prop) :=
  ∀ x, Equal F (R x) (T x)

def follow (R : X → Y → Prop) (T : Y → Z → Prop) (x : X) := image T (R x)

theorem prefixEq {F : Family Z} {R T : Y → Z → Prop}
    (h : Across F R T) (B : X → Y → Prop) :
    Across F (follow B R) (follow B T) := by
  intro x p a
  unfold follow
  rw [pullHit,pullHit]
  have e : pre R p=pre T p := by
    funext y
    exact propext (h y p a)
  rw [e]

theorem routeEq {R T : X → (I → A) → Prop}
    (h : Across (Views I A k) R T) (F : Mask (Route I J A)) :
    Across (Views J A k) (follow R (stage F)) (follow T (stage F)) :=
  fun x => sufficesMap (routed F k) (fun _ _ => trivial) (fun _ _ => trivial) (h x)

#print axioms routed
#print axioms prefixEq
#print axioms routeEq
end Menus

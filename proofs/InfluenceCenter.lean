import InfluenceMass
namespace Multilinear
namespace Influence
variable {i j n k d p q : Nat} {f g : Signal} {x s : Word}

def binary (n : Nat) (f : Signal) := ∀ x : Word, x.length=n → f x=0 ∨ f x=1

theorem side (a : binary (n+1) f) (b : Bool) : binary n (branch f b) :=
  fun _ m => a _ (by simp [m])

def center (f : Signal) : Signal := fun x => 2*f x+(-1)

theorem constant (c : Rat) (s : Word) (g : 0<s.count true) :
    coeff (fun _ => c) s=0 := by
  induction s with
  | nil => simp at g
  | cons b s ih =>
    cases b
    · exact ih (by simpa using g)
    rw [coeff,show delta (fun _ => c)=(fun _ => 0) by funext x;rw [delta,Rat.sub_self],
      Cut.coeffLinear.1]

theorem centered (a : degreeLE n d f) : degreeLE n d (center f) := by
  apply (degreeLaw _ _ _).mpr
  intro s m g
  unfold center
  simp only [Cut.coeffLinear.2.1 (fun x => 2*f x) (fun _ => -1),Cut.coeffLinear.2.2,
    (degreeLaw _ _ _).mp a s m g,constant (-1) s (by omega)]
  grind

theorem norm (h : binary n f) : energy n (center f)=((2^n : Nat):Rat) := by
  induction n generalizing f with
  | zero =>
    rcases h [] rfl with e|e <;> rw [energy,center,e] <;> grind
  | succ n ih =>
    change energy n (center (branch f false))+energy n (center (branch f true))=_
    rw [ih (side h false),ih (side h true),Nat.pow_succ,Nat.mul_two,Rat.natCast_add]

theorem countEdges (h : binary (n+1) f) :
    energy n (delta (center f))=4*(mass n (delta f) : Rat) := by
  induction n generalizing f with
  | zero =>
    change (2*f [true]+(-1)-(2*f [false]+(-1)))*(2*f [true]+(-1)-(2*f [false]+(-1)))=
      4*((if f [true]-f [false]=0 then 0 else 1 : Nat):Rat)
    split <;>
      rcases h [true] rfl with a|a <;> rcases h [false] rfl with b|b <;>
      grind
  | succ n ih =>
    let u (b : Bool) : Signal := fun x => match x with
      | [] => 0
      | c::t => f (c::b::t)
    have a (b) : binary (n+1) (u b) := by
      intro x p
      cases x with
      | nil => simp at p
      | cons c x => exact h _ (by simpa using congrArg Nat.succ p)
    change energy n (delta (center (u false)))+energy n (delta (center (u true)))=
      4*((mass n (delta (u false))+mass n (delta (u true)) : Nat):Rat)
    rw [ih (a false),ih (a true),Rat.natCast_add,Rat.mul_add]

#print axioms countEdges
end Influence
end Multilinear

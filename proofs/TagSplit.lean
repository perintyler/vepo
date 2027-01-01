import EndFinal
namespace EndTrim
open scoped Classical
variable {X : Type} {R : X → Nat → Nat → Prop} {x : X} {i j a b : Nat}

variable {d h k n : Nat} {ms ns : List Bool} {w u v : Word}

namespace Tags

variable {p q r f s t : Nat} {l m : Word}

theorem belowSize (h : Below u v) : u.length=v.length := by
  induction u generalizing v with
  | nil => cases v <;> simp [Below] at h ⊢
  | cons x u ih =>
    cases v with
    | nil => contradiction
    | cons y v => exact congrArg Nat.succ (ih h.2)

theorem belowSplit : Below w (u++v) ↔ ∃ l m, w=l++m ∧ Below l u ∧ Below m v := by
  constructor
  · induction u generalizing w with
    | nil => exact fun h => ⟨[],_,rfl,trivial,h⟩
    | cons b u ih =>
      intro h
      cases w with
      | nil => contradiction
      | cons c w =>
        obtain ⟨l,m,rfl,p,r⟩ := ih h.2
        exact ⟨c::l,m,rfl,⟨h.1,p⟩,r⟩
  rintro ⟨_,_,rfl,p,q⟩
  exact belowJoin p q

theorem onlyZero : Below w (pad n) ↔ w=pad n := by
  refine ⟨?_,by rintro rfl;exact selfBelow _⟩
  induction n generalizing w with
  | zero => cases w <;> simp [pad,Below]
  | succ n ih =>
    rw [show pad (n+1)=false::pad n from List.replicate_succ]
    match w with
    | [] => simp [Below]
    | true::_ => simp [Below]
    | false::_ =>
      intro h
      rw [ih h.2]

abbrev bits (n : Nat) := List.replicate n true

theorem runLaw : Emits (bits n) d w ↔ d=0 ∧ Below w (strip n) := by
  induction n generalizing w d with
  | zero =>
    constructor
    · intro h
      cases h
      exact ⟨rfl,trivial⟩
    rintro ⟨rfl,h⟩
    cases w
    · exact .nil
    contradiction
  | succ n ih =>
    rw [show bits (n+1)=true::bits n from List.replicate_succ]
    constructor
    · intro h
      cases h with
      | pair _ e =>
        obtain ⟨rfl,y⟩ := ih.mp e
        exact ⟨rfl,by simp [strip,Below,y]⟩
    rintro ⟨rfl,h⟩
    match w with
    | [] | [_] | true::_::_ => simp [strip,Below] at h
    | false::b::u => exact .pair b (ih.mpr ⟨rfl,h.2.2⟩)

#print axioms runLaw
end Tags
end EndTrim

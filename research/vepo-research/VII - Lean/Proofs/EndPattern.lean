import EndCancel
namespace EndTrim
open scoped Classical
variable {X : Type} {R : X → Nat → Nat → Prop} {x : X} {i j a b : Nat}

variable {d h k n : Nat} {ms ns : List Bool} {w u v : Word}

inductive Pattern : List Bool → Nat → Word → Prop
  | nil : Pattern [] 0 []
  | short {ms : List Bool} {d : Nat} {w : Word} : Pattern ms d w → Pattern (false::ms) (d+1) (false::w)
  | long {ms : List Bool} {d : Nat} {w : Word} : Pattern ms d w → Pattern (false::ms) d (false::false::w)
  | bit {ms : List Bool} {d : Nat} {w : Word} : Pattern ms d w → Pattern (true::ms) d (false::true::w)

def Below : Word → Word → Prop
  | [], [] => True
  | x::xs, y::ys => (x=true → y=true) ∧ Below xs ys
  | _, _ => False

theorem realize (a : Pattern ms d v) (e : Below w v) : Emits ms d w := by
  induction a generalizing w with
  | nil => cases w <;> simp [Below] at e;exact .nil
  | short a ih =>
    match w with
    | [] | true::_ => simp [Below] at e
    | false::w => exact .short (ih e.2)
  | long a ih =>
    match w with
    | [] | [_] | true::_::_ | false::true::_ => simp [Below] at e
    | false::false::w => exact .long (ih e.2.2)
  | bit a ih =>
    match w with
    | [] | [_] | true::_::_ => simp [Below] at e
    | false::b::w => exact .pair b (ih e.2.2)

theorem patterns : Emits ms d w ↔ ∃ v, Pattern ms d v ∧ Below w v := by
  constructor
  · intro e
    induction e with
    | nil => exact ⟨_,.nil,trivial⟩
    | short a ih =>
      obtain ⟨v,p,b⟩ := ih
      exact ⟨_,.short p,by simp [Below,b]⟩
    | long a ih =>
      obtain ⟨v,p,b⟩ := ih
      exact ⟨_,.long p,by simp [Below,b]⟩
    | pair i a ih =>
      obtain ⟨v,p,b⟩ := ih
      exact ⟨_,.bit p,by simp [Below,b]⟩
  rintro ⟨v,p,b⟩
  exact realize p b

#print axioms patterns
end EndTrim

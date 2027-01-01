import ReplyBatch
namespace Envelope
namespace ReplyCost
variable {Q : Type} {r a b : Q → Bool} {q : Q} {qs : List Q} {x y : Bool} {f g h e n k m p : Nat}

def drive : Nat → List Q → Nat → Tree Q
  | 0,qs,_ => .stop qs.isEmpty
  | _+1,[],_ => .stop true
  | _+1,_::_,0 => .stop false
  | n+1,q::qs,k+1 => .ask q fun y => match y with
    | none => drive n (q::qs) (k+1)
    | some true => drive n qs (k+1)
    | some false => drive n (q::qs) k

def negative (r : Q → Bool) (qs : List Q) := qs.countP fun q => !r q

def viable (r : Q → Bool) (x : Bool) (qs : List Q) (f k : Nat) :=
  (x=true → qs.all r=true ∧ f<k) ∧ (x=false → f<negative r qs)

theorem good (a : viable r x (q::qs) f (k+1)) :
    viable r x (if r q then qs else q::qs) f (if r q then k+1 else k) := by
  unfold viable at *
  cases p : r q <;> simp [negative,p] at * <;> grind

theorem bad (a : viable r x (q::qs) f (k+1)) (u : 0<f) :
    viable r x (if r q then q::qs else qs) (f-1) (if r q then k else k+1) := by
  unfold viable at *
  cases p : r q <;> simp [negative,p] at * <;> grind

theorem driveLaw (a : viable r x qs f k) (l : qs.length+k+e≤n+1) :
    safe r x (drive n qs k) f e n := by
  induction n generalizing qs f k e with
  | zero =>
    cases qs <;> cases x <;> simp [drive,viable,negative,safe] at * <;> omega
  | succ n ih =>
    cases qs with
    | nil => cases x <;> simp [drive,safe,viable,negative] at a ⊢
    | cons q qs =>
      rw [List.length_cons] at l
      cases k with
      | zero => cases x <;> simp [drive,safe,viable] at a ⊢
      | succ k =>
        rw [drive,safe,Nat.add_sub_cancel]
        refine ⟨by omega,?_,?_,fun v => ih a (by rw [List.length_cons];omega)⟩
        · have t := good a
          cases p : r q <;> simp [p] at t ⊢ <;> exact ih t (by first | omega | (rw [List.length_cons];omega))
        intro v
        have t := bad a v
        cases p : r q <;> simp [p] at t ⊢ <;> exact ih t (by first | omega | (rw [List.length_cons];omega))

#print axioms driveLaw
end ReplyCost
end Envelope

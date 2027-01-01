import ReplyDrive
namespace Envelope
namespace ReplyCost
variable {Q : Type} {r a b : Q → Bool} {q : Q} {qs : List Q} {x y : Bool} {f g h e n k m p : Nat}

def queue (qs : List Q) (f : Nat) := qs.flatMap fun q => List.replicate (f+1) q

def adaptive (qs : List Q) (f e : Nat) :=
  drive (qs.length*(f+1)+f+e) (queue qs f) (f+1)

theorem extent : (queue qs f).length=qs.length*(f+1) := by
  induction qs with
  | nil => simp [queue]
  | cons q qs ih =>
    unfold queue at *
    rw [List.flatMap_cons,List.length_append,List.length_replicate,ih,List.length_cons,
      Nat.add_mul,Nat.one_mul,Nat.add_comm]

theorem confirm :
    (queue qs f).all r=qs.all r ∧ negative r (queue qs f)=negative r qs*(f+1) := by
  induction qs with
  | nil => simp [queue,negative]
  | cons q qs ih =>
    unfold queue negative at *
    rw [List.flatMap_cons,List.all_append,List.all_replicate,List.countP_append,
      List.countP_replicate,ih.1,ih.2,List.all_cons,List.countP_cons]
    cases p : r q <;> simp [Nat.add_mul,Nat.add_comm]

theorem enough : viable r (qs.all r) (queue qs f) f (f+1) := by
  rw [viable,confirm.1,confirm.2]
  refine ⟨fun e => ⟨e,by omega⟩,?_⟩
  intro e
  have p : 0<negative r qs := by
    induction qs with
    | nil => simp at e
    | cons q qs ih =>
      unfold negative at *
      cases v : r q <;> simp [v] at e ⊢
      exact e
  exact Nat.lt_of_lt_of_le (Nat.lt_succ_self f) (by simpa using Nat.mul_le_mul_right (f+1) p)

theorem adaptiveLaw : safe r (qs.all r) (adaptive qs f e) f e (qs.length*(f+1)+f+e) :=
  driveLaw enough (by rw [extent];omega)

#print axioms adaptiveLaw
end ReplyCost
end Envelope

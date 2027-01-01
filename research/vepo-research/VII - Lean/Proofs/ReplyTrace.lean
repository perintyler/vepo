import ReplyQueue
namespace Envelope
namespace ReplyCost
variable {Q : Type} {r a b : Q → Bool} {q : Q} {qs : List Q} {x y : Bool} {f g h e n k m p : Nat}

inductive Event where
  | deliver
  | flip
  | erase
  deriving DecidableEq, Repr

def play (r : Q → Bool) : Tree Q → List Event → Bool × List (Q × Option Bool)
  | .stop x,_ => (x,[])
  | .ask q t,es =>
    let b := match es.headD .deliver with
      | .deliver => some (r q)
      | .flip => some (!r q)
      | .erase => none
    let z := play r (t b) es.tail
    (z.1,(q,b)::z.2)

variable {t : Tree Q} {es : List Event}

theorem playLaw (u : safe r x t f e n) (a : es.count .flip≤f) (b : es.count .erase≤e) :
    (play r t es).1=x ∧ (play r t es).2.length≤n := by
  induction t generalizing es f e n with
  | stop => exact ⟨u,Nat.zero_le _⟩
  | ask q t ih =>
    rw [safe] at u
    have step : ∀ y f e, safe r x (t y) f e (n-1) →
        es.tail.count .flip≤f → es.tail.count .erase≤e →
        (play r (t y) es.tail).1=x ∧ (play r (t y) es.tail).2.length+1≤n := by
      intro y f e v i j
      obtain ⟨p,l⟩ := ih _ v i j
      exact ⟨p,by omega⟩
    cases es with
    | nil => exact step _ _ _ u.2.1 a b
    | cons c es =>
      cases c <;> simp at a b
      · exact step _ _ _ u.2.1 a b
      · exact step _ _ _ (u.2.2.1 (by omega)) (by simp;omega) b
      exact step _ _ _ (u.2.2.2 (by omega)) a (by simp;omega)

#print axioms playLaw
end ReplyCost
end Envelope

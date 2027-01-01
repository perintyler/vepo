import ReplyPair
namespace Envelope
namespace ReplyCost
variable {Q : Type} {r a b : Q → Bool} {q : Q} {qs : List Q} {x y : Bool} {f g h e n k m p : Nat}

variable {t : Tree Q} {next : Option Bool → Tree Q}

theorem step (v : safe a false (.ask q next) g e n) (p : r q=a q) :
    safe a false (next (some (r q))) g e (n-1) := by
  rw [p]
  rw [safe] at v
  exact v.2.1

theorem spend (v : safe a false (.ask q next) g e n) (p : r q≠a q) (u : 0<g) :
    safe a false (next (some (r q))) (g-1) e (n-1) := by
  have z : r q=(!a q) := by cases i : r q <;> cases j : a q <;> grind
  rw [z]
  rw [safe] at v
  exact v.2.2.1 u

theorem triple (d : apart r a b) (u : safe r true t f e n)
    (v : safe a false t g e n) (w : safe b false t h e n) : f+g+h+e+2≤n := by
  induction t generalizing n g h with
  | stop => simp only [safe] at u v;grind
  | ask q t ih =>
    rw [safe] at u
    obtain ⟨_,p,_⟩ := u
    by_cases x : r q=a q
    · have j := step v x
      by_cases y : r q=b q
      · have := ih _ p j (step w y)
        omega
      by_cases l : 0<h
      · have := ih _ p j (spend w y l)
        omega
      have := pair p j
      omega
    have k := step w ((d q).resolve_left x)
    by_cases l : 0<g
    · have := ih _ p (spend v x l) k
      omega
    have := pair p k
    omega

#print axioms triple
end ReplyCost
end Envelope

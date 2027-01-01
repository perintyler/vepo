import OneBill
namespace Envelope
namespace ReplyCost
variable {Q : Type} {r a b : Q → Bool} {q : Q} {qs : List Q} {x y : Bool} {f g h e n k m p : Nat}

inductive Tree (Q : Type) where
  | stop (v : Bool)
  | ask (query : Q) (next : Option Bool → Tree Q)

def safe (r : Q → Bool) (x : Bool) : Tree Q → Nat → Nat → Nat → Prop
  | .stop y,_,_,_ => y=x
  | .ask q t,f,e,n =>
    0<n ∧ safe r x (t (some (r q))) f e (n-1) ∧
    (0<f → safe r x (t (some (!r q))) (f-1) e (n-1)) ∧
    (0<e → safe r x (t none) f (e-1) (n-1))

def apart (r a b : Q → Bool) := ∀ q, r q=a q ∨ r q=b q

variable {t : Tree Q}

theorem pair (u : safe r true t f e n) (v : safe a false t g e n) : f+g+e+1≤n := by
  induction t generalizing f g e n with
  | stop => simp only [safe] at u v;grind
  | ask q t ih =>
    rw [safe] at u v
    obtain ⟨l,j,k,w⟩ := u
    obtain ⟨_,p,d,h⟩ := v
    by_cases z : r q=a q
    · rw [z] at j
      have := ih _ j p
      omega
    have y : (!r q)=a q := by cases b : r q <;> cases c : a q <;> grind
    have i : (!a q)=r q := by rw [←y];simp
    by_cases s : 0<f
    · have m := k s
      rw [y] at m
      have := ih _ m p
      omega
    by_cases b : 0<g
    · have m := d b
      rw [i] at m
      have := ih _ j m
      omega
    by_cases c : 0<e
    · have := ih _ (w c) (h c)
      omega
    omega

#print axioms pair
end ReplyCost
end Envelope

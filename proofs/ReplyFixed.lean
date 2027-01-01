import ReplyThree
namespace Envelope
namespace ReplyCost
variable {Q : Type} {r a b : Q → Bool} {q : Q} {qs : List Q} {x y : Bool} {f g h e n k m p : Nat}

def gaps (r a : Q → Bool) (qs : List Q) :=
  qs.countP fun q => decide (r q≠a q)

inductive Fixed : Tree Q → List Q → Prop
  | stop (x : Bool) : Fixed (.stop x) []
  | ask {q : Q} {t : Option Bool → Tree Q} {qs : List Q} :
      (∀ y, Fixed (t y) qs) → Fixed (.ask q t) (q::qs)

variable {t : Tree Q}

theorem gapsLaw (l : Fixed t qs) (u : safe r true t f e n)
    (v : safe a false t g e n) : f+g+e+1≤gaps r a qs := by
  induction l generalizing f g e n with
  | stop => simp [safe] at u v;grind
  | @ask q t qs _ ih =>
    rw [safe] at u v
    obtain ⟨l,j,k,w⟩ := u
    obtain ⟨_,p,d,h⟩ := v
    by_cases z : r q=a q
    · rw [z] at j
      simpa [gaps,List.countP_cons,z] using ih _ j p
    have y : (!r q)=a q := by cases b : r q <;> cases c : a q <;> grind
    have i : (!a q)=r q := by rw [←y];simp
    have eq : gaps r a (q::qs)=gaps r a qs+1 := by simp [gaps,z]
    rw [eq]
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

theorem disjoint (d : apart r a b) (qs : List Q) :
    gaps r a qs+gaps r b qs≤qs.length := by
  induction qs with
  | nil => simp [gaps]
  | cons q qs ih =>
    have := d q
    unfold gaps at *
    rw [List.countP_cons,List.countP_cons,List.length_cons]
    simp only [decide_eq_true_eq]
    grind

theorem limit (l : Fixed t qs) (u : safe r true t f e n) : qs.length≤n := by
  induction l generalizing n with
  | stop => simp
  | ask _ ih =>
    rw [safe] at u
    have := ih _ u.2.1
    rw [List.length_cons]
    omega

theorem fixedLower (l : Fixed t qs) (d : apart r a b) (u : safe r true t f e n)
    (v : safe a false t f e n) (w : safe b false t f e n) : 2*(2*f+e+1)≤n := by
  have := gapsLaw l u v
  have := gapsLaw l u w
  have := disjoint d qs
  have := limit l u
  omega

#print axioms gapsLaw
#print axioms fixedLower
end ReplyCost
end Envelope

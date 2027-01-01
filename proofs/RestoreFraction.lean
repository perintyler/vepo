import RestoreLaw
namespace Occupancy
namespace Posterior
open Hall Hall.Seed Hall.Seed.Anonymous Batch Marginal Marginal.Stop Marginal.Stop.Many
open scoped Classical
variable {I X Y Z K : Type} {is js : List I} {obs : I → List X} {key : X → K}
variable {accept : I → Y → Prop} {choices : List Y} {n : Nat} {f g : Int}

namespace Restore
variable [DecidableEq X] [DecidableEq K] {i j : I} {x y : X} {k : K} {D : Nat}
variable {xs ys : List X} {row : K → List X}

def reduced (b a : Nat) := b / b.gcd a

theorem reducedLaw {b : Nat} (q : 0<b) (a D : Nat) :
    reduced b a ∣ D ↔ b ∣ D*a := by
  have p := Nat.gcd_pos_of_pos_left a q
  have e : b.gcd a*(b/b.gcd a)=b := Nat.mul_div_cancel' (Nat.gcd_dvd_left _ _)
  have f : b.gcd a*(a/b.gcd a*D)=D*a := by
    rw [← Nat.mul_assoc,Nat.mul_div_cancel' (Nat.gcd_dvd_right _ _),Nat.mul_comm]
  constructor
  · intro h
    have t := Nat.mul_dvd_mul_left (b.gcd a)
      (Nat.dvd_mul_left_of_dvd h (a/b.gcd a))
    unfold reduced at t
    rw [e,f] at t
    exact t
  intro h
  apply Nat.Coprime.dvd_of_dvd_mul_left (Nat.coprime_div_gcd_div_gcd p)
  apply Nat.dvd_of_mul_dvd_mul_left p
  rw [e,f]
  exact h

theorem lcmLaw (l : List Nat) (D : Nat) : Anonymous.common l ∣ D ↔ ∀ n∈l, n ∣ D := by
  constructor
  · exact fun h _ m => Nat.dvd_trans (Anonymous.multiple m) h
  intro h
  induction l with
  | nil => exact Nat.one_dvd _
  | cons j l ih =>
    exact Nat.lcm_dvd (h _ List.mem_cons_self) (ih (fun _ m => h _ (List.mem_cons_of_mem _ m)))

#print axioms reducedLaw
end Restore
end Posterior
end Occupancy

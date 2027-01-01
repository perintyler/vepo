import RestoreProduct
namespace Occupancy
namespace Posterior
open Hall Hall.Seed Hall.Seed.Anonymous Batch Marginal Marginal.Stop Marginal.Stop.Many
open scoped Classical
variable {I X Y Z K : Type} {is js : List I} {obs : I → List X} {key : X → K}
variable {accept : I → Y → Prop} {choices : List Y} {n : Nat} {f g : Int}

namespace Restore
variable [DecidableEq X] [DecidableEq K] {i j : I} {x y : X} {k : K} {D : Nat}
variable {xs ys : List X} {row : K → List X}

theorem gcdPower (a b n : Nat) (p : 0<a) :
    (a^n).gcd (b^n)=(a.gcd b)^n := by
  have q := Nat.gcd_pos_of_pos_left b p
  have h := (Nat.coprime_div_gcd_div_gcd q).pow n n
  have u := Nat.gcd_mul_left ((a.gcd b)^n) ((a/a.gcd b)^n) ((b/a.gcd b)^n)
  rw [h.gcd_eq_one,Nat.mul_one,← Nat.mul_pow,← Nat.mul_pow,
    Nat.mul_div_cancel' (Nat.gcd_dvd_left _ _),Nat.mul_div_cancel' (Nat.gcd_dvd_right _ _)] at u
  exact u

theorem lcmPower (a b n : Nat) (p : 0<a) :
    (a.lcm b)^n=(a^n).lcm (b^n) := by
  apply Nat.eq_of_mul_eq_mul_left (Nat.pow_pos (Nat.gcd_pos_of_pos_left b p) (n:=n))
  rw [← Nat.mul_pow,Nat.gcd_mul_lcm,← gcdPower a b n p,Nat.gcd_mul_lcm,Nat.mul_pow]

theorem fractionPower (b a n : Nat) (p : 0<b) :
    reduced (b^n) (a^n)=reduced b a^n := by
  rw [reduced,reduced,gcdPower _ _ _ p,Nat.div_pow (Nat.gcd_dvd_left _ _)]

theorem joint {l : List Nat} (p : ∀ x∈l, 0<x) (n D : Nat)
    (h : ∀ x∈l, x^n ∣ D) : (Anonymous.common l)^n ∣ D := by
  induction l with
  | nil => simp [Anonymous.common]
  | cons x l ih =>
    rw [Anonymous.common,lcmPower _ _ _ (p x List.mem_cons_self)]
    exact Nat.lcm_dvd (h x List.mem_cons_self) (ih (fun _ m => p _ (List.mem_cons_of_mem _ m))
      (fun _ m => h _ (List.mem_cons_of_mem _ m)))

#print axioms joint
end Restore
end Posterior
end Occupancy

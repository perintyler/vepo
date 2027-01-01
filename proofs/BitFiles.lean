import BitLayout
namespace Multilinear

variable {m n b k : Nat} {f g : Signal} {x y : Word}

open Comparator.Literal

theorem literalTop (k b : Nat) : top (4*k*b) (filePass b k)=((2:Rat)^(b-1))^(2*k) := by
  have e := productTop (List.replicate (2*k) b)
  rw [List.sum_replicate_nat,uniform,evenPower,show 2*(2*k*b)=4*k*b by grind] at e
  exact (congrTop (fun _ p => law p)).trans e

theorem literalDegree (k b d : Nat) : degreeLE (4*k*b) d (filePass b k) ↔ 4*k*b≤d := by
  apply maximal
  have p : signed (List.replicate (2*k) b)≠0 := by
    generalize List.replicate (2*k) b=bs
    induction bs with
    | nil => decide
    | cons m bs ih => rw [signed];have := nonzero m;grind
  rw [uniform,evenPower] at p
  rwa [literalTop]

def scale (m b : Nat) (x : Word) := zeroes (total x*2^(m-b))

def scaled (m : Nat) : List Nat → Word → Word
  | [],_ => []
  | b::bs,x => scale m b (x.take (2*b)) ++ true::scaled m bs (x.drop (2*b))

theorem cleanScaled (m b : Nat) (p : b≤m) (x z : Word) :
    clean (2^m) (scale m b x ++ true::z) ↔ total x<2^b ∧ clean (2^m) z := by
  have e : total x*2^(m-b)<2^m ↔ total x<2^b := by
    have r : 2^b*2^(m-b)=2^m := by rw [← Nat.pow_add,Nat.add_sub_of_le p]
    exact (show total x*2^(m-b)<2^m ↔ total x*2^(m-b)<2^b*2^(m-b) by rw [r]).trans
      (Nat.mul_lt_mul_right (Nat.two_pow_pos _))
  have q := separate (2^m-1) (total x*2^(m-b)) z
  rw [Comparator.levels,e] at q
  exact q

theorem scaledLaw (bs : List Nat) (h : ∀ b∈bs, b≤m) (x : Word) :
    bit (clean (2^m) (scaled m bs x))=product bs x := by
  induction bs generalizing x with
  | nil =>
    have p := last (2^m-1) 0
    rw [Comparator.levels] at p
    exact ite_eq_left (p.mpr (Nat.two_pow_pos _))
  | cons b bs ih =>
    rw [scaled,cleanScaled _ _ (h b (by simp)),andBit,ih (fun b p => h b (by simp [p])),product]
    by_cases z : total (x.take (2*b))<2^b <;> simp [bit,test,z]

theorem scaledDegree (bs : List Nat) (h : ∀ b∈bs, b≤m) (k : Nat) :
    degreeLE (2*bs.sum) k (fun x => bit (clean (2^m) (scaled m bs x))) ↔ 2*bs.sum≤k := by
  simp only [scaledLaw bs h,productDegree]

#print axioms literalTop
#print axioms literalDegree
#print axioms scaledDegree
end Multilinear

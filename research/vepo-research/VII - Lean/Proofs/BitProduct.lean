import BitDegree
namespace Multilinear

variable {m n b k : Nat} {f g : Signal} {x y : Word}

def product : List Nat → Signal
  | [],_ => 1
  | b::bs,x => test b (x.take (2*b)) * product bs (x.drop (2*b))

def signed : List Nat → Rat
  | [] => 1
  | b::bs => weight b*signed bs

theorem productTop (bs : List Nat) :
    top (2*bs.sum) (product bs)=signed bs := by
  induction bs with
  | nil => rfl
  | cons b bs ih =>
    rw [List.sum_cons,Nat.mul_add]
    exact (tensor (2*b) (2*bs.sum) (test b) (product bs)).trans
      (by rw [sign,ih];rfl)

theorem productDegree (bs : List Nat) (k : Nat) :
    degreeLE (2*bs.sum) k (product bs) ↔ 2*bs.sum≤k := by
  apply maximal
  rw [productTop]
  induction bs with
  | nil => decide
  | cons b bs ih =>
    rw [signed]
    have := nonzero b
    grind

theorem uniform (n b : Nat) :
    signed (List.replicate n b)=(weight b)^n := by
  induction n with
  | zero => rw [Rat.pow_zero];rfl
  | succ n ih => rw [List.replicate_succ,signed,ih,Rat.pow_succ,Rat.mul_comm]

theorem square (b : Nat) : weight b*weight b=(2:Rat)^(b-1) * 2^(b-1) := by
  have h : (-1:Rat)^b*(-1:Rat)^b=1 := by
    induction b with
    | zero => grind
    | succ b ih => rw [Rat.pow_succ];grind
  unfold weight
  grind

theorem evenPower (k b : Nat) :
    (weight b)^(2*k)=((2:Rat)^(b-1))^(2*k) := by
  induction k with
  | zero => grind
  | succ k ih =>
    rw [Nat.mul_succ,Rat.pow_succ,Rat.pow_succ,ih,Rat.pow_succ,Rat.pow_succ]
    have := square b
    grind

#print axioms productDegree
#print axioms evenPower
end Multilinear

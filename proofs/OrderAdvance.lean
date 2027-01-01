import OrderLaw
namespace Envelope
namespace OrderedDepth
open RankedFork
variable {ids w xs ys zs bs : Word} {a b i j x y c n m B d k e T : Nat} {q : Test} {v : Bool}

def width : Nat → Nat
  | 0 => 0
  | n+1 => 2^n

def advance (x : Nat) : Nat → Nat
  | 0 => x
  | n+1 => ((x+(2^n-1))/2^n+1)*2^n

def finish (x : Nat) (xs : Word) := xs.foldl advance x

theorem aligned : 2^n ∣ advance x (n+1) := by
  rw [advance]
  exact Nat.dvd_mul_left _ _

theorem room : x+width n≤advance x n := by
  cases n with
  | zero => exact Nat.le_refl _
  | succ n =>
    rw [width,advance,Nat.succ_mul]
    have h := Nat.two_pow_pos n
    have t := (Nat.div_le_iff_le_mul h).mp
      (Nat.le_refl ((x+(2^n-1))/2^n))
    omega

theorem grow : x≤advance x n := Nat.le_trans (Nat.le_add_right _ (width n)) room

theorem mono (h : x≤y) : advance x n≤advance y n := by
  cases n with
  | zero => exact h
  | succ n =>
    rw [advance,advance]
    exact Nat.mul_le_mul_right _ (Nat.succ_le_succ (Nat.div_le_div_right (Nat.add_le_add_right h _)))

theorem shift (h : width n≤2^k) : advance (x+2^k) n=advance x n+2^k := by
  cases n with
  | zero => rfl
  | succ n =>
    rw [width,Nat.pow_le_pow_iff_right (by decide : 1<2)] at h
    obtain ⟨z,e⟩ := Nat.pow_dvd_pow 2 h
    rw [advance,advance,e,show x+2^n*z+(2^n-1)=x+(2^n-1)+2^n*z by omega,
      Nat.add_mul_div_left _ _ (Nat.two_pow_pos _),
      Nat.add_right_comm _ z 1,Nat.add_mul,Nat.mul_comm z]

theorem origin : advance 0 n=width n := by
  cases n with
  | zero => rfl
  | succ n =>
    have a : 2^n-1<2^n := by have := Nat.two_pow_pos n;omega
    simp [advance,width,Nat.div_eq_of_lt a]

theorem start : x≤finish x xs := by
  induction xs generalizing x with
  | nil => exact Nat.le_refl _
  | cons a xs ih => exact Nat.le_trans grow (ih (x:=advance x a))

theorem monotone (h : x≤y) : finish x xs≤finish y xs := by
  induction xs generalizing x y with
  | nil => exact h
  | cons a xs ih => exact ih (mono (n:=a) h)

theorem whole : finish x (xs++ys)=finish (finish x xs) ys := by
  simp [finish]

#print axioms room
#print axioms shift
end OrderedDepth
end Envelope

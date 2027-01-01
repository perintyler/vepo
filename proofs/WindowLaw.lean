import WindowCounts
namespace EndTrim
namespace Layers
namespace Window
open Graph Tags
open scoped Classical
variable {m n g q x y i j k l : Nat} {xs ys : List Nat}
variable {G : Nat → Nat → Prop}

variable {ms w u v : Word} {r s D K P : Nat} {A : Nat → Prop}

noncomputable def rate (q : Nat) (A : Nat → Prop) (xs : List Nat) := points A (endsAt q xs)

def exactAt (ms : Word) (q K n : Nat) (A : Nat → Prop) (xs : List Nat) :=
  weight (fullList ms q) (ends ms q) (atShift ms q) xs*power ((n+2)*markers ms)=
    power (width ms q+K*rate q A xs)

theorem exactAtLaw (a : 0<q) (c : Counts ms q K A) (h : xs∈picks n (shifts q))
    : exactAt ms q K n A xs ↔
      noTriple (cells ms q) (marked ms) (endsAt q xs) := by
  have e := endFits (fitPick h)
  have b : pairsCorrect (cells ms q) (marked ms) A K (endsAt q xs) :=
    (incEnd a h).imp_of_mem (fun {_ _} _ v y => c.two _ _ y (e _ v))
  have f := pairExact (fun i y => c.one i (e i y)) b
  rw [←freeCount (fitPick h),endsAt,List.length_cons,List.length_append,lengthPick h,
    List.length_singleton,cells,List.length_range] at f
  rw [exactAt,mass (fitPick h),←addPow,power,power,Int.ofNat_inj,Nat.pow_right_inj (by decide)]
  rw [cells,endsAt,←f]
  unfold rate endsAt
  rw [Nat.mul_comm K (points ..),show n+1+1=n+2 by omega]
  omega

theorem countLaw (a : 0<q) (c : Counts ms q K A) (h : xs∈picks n (shifts q))
    (z : (n+2)*markers ms≤width ms q) :
    weight (fullList ms q) (ends ms q) (atShift ms q) xs=
        power (exponent (width ms q) (markers ms) K n (rate q A xs)) ↔
      noTriple (cells ms q) (marked ms) (endsAt q xs) := by
  rw [← exactAtLaw a c h,exactAt,mass (fitPick h),←addPow]
  simp only [power,Int.ofNat_inj,Nat.pow_right_inj (by decide : 1<2),exponent]
  omega

#print axioms exactAtLaw
#print axioms countLaw
end Window
end Layers
end EndTrim

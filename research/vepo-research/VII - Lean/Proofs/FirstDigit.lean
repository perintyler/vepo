import ResidualSum
namespace Occupancy
namespace Single
variable {T b j m : Nat} {f : Row}

def rest (T b j : Nat) (f : Row) :=
  tailSum T j (fun i => f i*base T b i)
def unit (T b : Nat) := base T b 0-base T b 1

theorem smallerTail (a : Valid T T f) (p : 2≤j) :
    tailSum T j f≤↑(T/2:Nat) := by
  apply Int.le_trans _ (doubles a)
  apply mono
  intro i l
  have := a.1 i (by omega)
  split <;> split <;> omega

theorem nonneg (a : Valid T T f) (b j : Nat) : 0≤rest T b j f :=
  positive (fun i _ u => Int.mul_nonneg (a.1 i u) (nonnegative _ _ _))

theorem power (i : Nat) (l : i≤T) : base T b i=((T:Int)-i)^b := by
  unfold base
  rw [Int.natCast_pow,Int.ofNat_sub l]

theorem equation (_a : Valid T T f) (b : Nat) :
    forecast T T f b=distinct T f*base T b 0-rest T b 1 f := by
  rw [← initial,← scale]
  unfold rest tailSum
  rw [← sub]
  apply ext
  intro i l
  dsimp only
  rw [power _ (Nat.zero_le T),power _ (by omega : i≤T)]
  by_cases p : i=0
  · simp [p]
  · simp only [show 1≤i by omega,↓reduceIte,Int.natCast_zero,Int.sub_zero,Int.mul_sub]

theorem extra (a : Valid T T f) (b : Nat) (p : 0<T) :
    let e := forecast T T f b-distinct T f*unit T b
    0≤e ∧ e≤↑(T/2:Nat)*base T b 1 := by
  have e : forecast T T f b-distinct T f*unit T b=
      tailSum T 2 f*base T b 1-rest T b 2 f := by
    rw [equation a,← initial]
    unfold unit rest
    rw [peel f p,peel (fun i => f i*base T b i) p]
    change (f 1+tailSum T 2 f)*base T b 0-
      (f 1*base T b 1+rest T b 2 f)-(f 1+tailSum T 2 f)*(base T b 0-base T b 1)=_
    unfold rest
    grind
  dsimp only
  rw [e]
  constructor
  · have t : rest T b 2 f ≤ tailSum T 2 f*base T b 1 := by
      rw [← scale]
      exact tailMono fun i h l => Int.mul_le_mul_of_nonneg_left (falls (by omega)) (a.1 _ l)
    omega
  · have t := Int.mul_le_mul_of_nonneg_right (doubles a) (nonnegative T b 1)
    have := nonneg a b 2
    omega

theorem cardinality (a : Valid T T f) (p : 0<T) (u : Enough T b) :
    forecast T T f b / unit T b=distinct T f := by
  have l := next u p
  rw [Int.add_mul,Int.one_mul,Nat.zero_add] at l
  have z := Int.mul_nonneg (Int.natCast_nonneg (T/2)) (nonnegative T b 1)
  have h : ↑(T/2:Nat)*base T b 1<unit T b := by unfold unit; omega
  have e := extra a b p
  dsimp only at e
  apply (Int.ediv_eq_iff_of_pos (by omega : 0<unit T b)).mpr
  omega
#print axioms cardinality
end Single
end Occupancy

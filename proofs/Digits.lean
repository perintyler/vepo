import FirstDigit
namespace Occupancy
namespace Single
variable {T b j m : Nat} {f : Row}

theorem room (a : Valid T T f) (p : 0<j) (q : j<T) (h : Enough T b) :
    rest T b (j+1) f < base T b j := by
  have m : rest T b (j+1) f≤tailSum T (j+1) f*base T b (j+1) := by
    rw [← scale]
    exact tailMono fun i l u => Int.mul_le_mul_of_nonneg_left (falls l) (a.1 i u)
  have z := Int.mul_le_mul_of_nonneg_right (smallerTail a (by omega : 2≤j+1))
    (nonnegative T b (j+1))
  have r := next h q
  rw [Int.add_mul,Int.one_mul] at r
  have := nonnegative T b (j+1)
  omega

theorem quotient (a : Valid T T f) (p : 0<j) (q : j<T) (h : Enough T b) :
    rest T b j f/base T b j=f j := by
  have t := room a p q h
  have l := nonneg a b (j+1)
  apply (Int.ediv_eq_iff_of_pos (by omega : 0<base T b j)).mpr
  have e : rest T b j f=f j*base T b j+rest T b (j+1) f :=
    peel _ (Nat.le_of_lt q)
  omega

def state (T b : Nat) (N : Int) : Nat → Int × Int
  | 0 =>
    let n := N / unit T b
    (n*base T b 0-N,n)
  | j+1 =>
    let z := state T b N j
    let c := z.1 / base T b (j+1)
    (z.1-c*base T b (j+1),z.2-c)

theorem invariant (a : Valid T T f) (p : j<T) (h : Enough T b) :
    state T b (forecast T T f b) j=(rest T b (j+1) f,tailSum T (j+1) f) := by
  induction j with
  | zero =>
    rw [state]
    dsimp only
    rw [cardinality a p h,initial,equation a]
    simp
    omega
  | succ j ih =>
    rw [state]
    dsimp only
    rw [ih (by omega)]
    dsimp only
    rw [quotient a (by omega) p h]
    have r := peel (fun i => f i*base T b i) (Nat.le_of_lt p)
    have u := peel f (Nat.le_of_lt p)
    unfold rest
    rw [r,u]
    simp; omega

def decode (T b : Nat) (N : Int) (i : Nat) : Int :=
  let z := state T b N (i-1)
  if i=T then z.2 else z.1/base T b i

theorem recover (a : Valid T T f) (h : Enough T b) :
    Same T (decode T b (forecast T T f b)) f := by
  intro i l u
  unfold decode
  rw [invariant a (by omega) h,Nat.sub_add_cancel l]
  dsimp only
  split
  · next e =>
    subst i
    rw [peel f (Nat.le_refl T),nil _ _ (by omega),Int.add_zero]
  · exact quotient a l (by omega) h
#print axioms recover
end Single
end Occupancy

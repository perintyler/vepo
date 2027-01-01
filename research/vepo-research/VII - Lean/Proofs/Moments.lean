import Middle
namespace Occupancy
open PairBound
abbrev Row := Nat → Int
variable {n k b : Nat} {T : Int} {f g : Row}

def sum : Nat → Row → Int
  | 0,_ => 0
  | n+1,f => sum n f+f n

theorem ext (e : ∀ i<n, f i=g i) : sum n f=sum n g := by
  induction n with
  | zero => rfl
  | succ n ih => rw [sum,sum,ih (fun i l => e i (by omega)),e n (by omega)]

theorem mono (h : ∀ i<n, f i≤g i) : sum n f≤sum n g := by
  induction n with
  | zero => exact Int.le_refl _
  | succ n ih =>
    rw [sum,sum]
    exact Int.add_le_add (ih fun i l => h i (by omega)) (h n (by omega))

theorem shift (n : Nat) (f : Row) :
    sum (n+1) f=f 0+sum n (fun i => f (i+1)) := by
  induction n with
  | zero => simp [sum]
  | succ n ih => rw [sum,ih,sum.eq_2 (fun i => f (i+1)) n]; omega

theorem sub (n : Nat) (f g : Row) :
    sum n (fun i => f i-g i)=sum n f-sum n g := by
  induction n <;> simp_all [sum] <;> omega

theorem times (n : Nat) (a : Int) (f : Row) :
    sum n (fun i => a*f i)=a*sum n f := by
  induction n <;> simp_all [sum,Int.mul_add]

def moment (n : Nat) (T : Int) (f : Row) (b : Nat) :=
  sum n (fun i => f i*(T-i)^b)

def Vanish (n : Nat) (T : Int) (f : Row) (k : Nat) :=
  ∀ b<k, moment n T f b=0

theorem reduce (h : Vanish (n+1) T f (k+1)) :
    Vanish n T (fun i => (n-(i:Int))*f i) k := by
  intro b l
  have p : moment (n+1) T (fun i => (n-(i:Int))*f i) b =
      moment (n+1) T f (b+1)-(T-n)*moment (n+1) T f b := by
    unfold moment
    rw [← times,← sub]
    apply ext
    intro i _
    rw [Int.pow_succ]
    grind
  rw [h (b+1) (by omega),h b (by omega)] at p
  unfold moment at *
  rw [sum] at p
  simpa using p

theorem injective (h : Vanish n T f n) : ∀ i<n, f i=0 := by
  induction n generalizing f with
  | zero => simp
  | succ n ih =>
    have d (i) (b : i<n) : f i=0 := by
      have e := ih (reduce h) i b
      exact (Int.mul_eq_zero.mp e).resolve_left (by omega)
    have z := h 0 (by omega)
    simp only [moment,Int.pow_zero,Int.mul_one] at z
    rw [sum,ext (g:=fun _ => 0) d] at z
    have a : sum n (fun _ => 0)=0 := by
      clear ih d h z
      induction n <;> simp_all [sum]
    intro i b
    by_cases u : i=n
    · subst i; omega
    exact d _ (by omega)
#print axioms injective
end Occupancy

import OccupancyKernel
namespace Occupancy
open PairBound
variable {n k b : Nat} {T : Int} {f g : Row}

def mass (k : Nat) (f : Row) := sum (k+1) (fun i => (i:Int)*f i)
def Valid (k : Nat) (T : Int) (f : Row) :=
  (∀ i≤k, 0≤f i) ∧ mass k f=T

def forecast (k : Nat) (T : Int) (f : Row) (b : Nat) :=
  sum (k+1) (fun i => f i*(T^b-(T-i)^b))

def Match (k : Nat) (T : Int) (f g : Row) (n : Nat) :=
  ∀ b≤n, forecast k T f b=forecast k T g b

def Same (k : Nat) (f g : Row) := ∀ i, 0<i → i≤k → f i=g i
def distinct (k : Nat) (f : Row) := sum k (fun i => f (i+1))
def center (k : Nat) (f : Row) (i : Nat) := if i=0 then -distinct k f else f i

theorem formula (k b : Nat) (T : Int) (f : Row) :
    forecast k T f b= -moment (k+1) T (center k f) b := by
  unfold forecast moment
  rw [shift,shift k]
  simp only [Int.natCast_zero,Int.sub_zero,Int.sub_self,Int.mul_zero,Int.zero_add,
    center,↓reduceIte,Nat.succ_ne_zero,distinct,Int.mul_sub,sub]
  have z : sum k (fun i => f (i+1)*T^b) = T^b*sum k (fun i => f (i+1)) := by
    rw [← times]
    exact ext (fun _ _ => Int.mul_comm _ _)
  rw [z]
  grind

theorem sameForecast (h : Same k f g) (T : Int) (b : Nat) :
    forecast k T f b=forecast k T g b := by
  apply ext
  intro i l
  by_cases e : i=0
  · simp [e]
  · rw [h i (by omega) (by omega)]

theorem normalize (h : Match k T f g n) :
    Vanish (k+1) T (fun i => center k f i-center k g i) (n+1) := by
  intro b l
  have d := h b (by omega)
  rw [formula,formula] at d
  rw [difference]
  omega

theorem recovery : Match k T f g k ↔ Same k f g := by
  refine ⟨?_,fun h b _ => sameForecast h _ _⟩
  intro h i l u
  have p := injective (normalize h) i (by omega)
  simp [center,show i≠0 by omega] at p
  omega

theorem ambiguity (h : Match (k+1) T f g k) :
    ∀ i, 0<i → i≤k+1 → f i-g i=(distinct (k+1) g-distinct (k+1) f)*alt (k+1) i := by
  intro i l u
  have a := kernel (normalize h) i u
  simp only [center,Nat.ne_of_gt l,↓reduceIte] at a
  rw [a]
  grind

theorem withSize (h : Match (k+1) T f g k) (s : distinct (k+1) f=distinct (k+1) g) :
    Same (k+1) f g := by
  intro i l u
  have a := ambiguity h i l u
  rw [s,Int.sub_self,Int.zero_mul] at a
  omega
#print axioms recovery
#print axioms ambiguity
#print axioms withSize
end Occupancy

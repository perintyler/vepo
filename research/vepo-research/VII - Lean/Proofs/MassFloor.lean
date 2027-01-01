import Forecast
namespace Occupancy
open PairBound
variable {n k b : Nat} {T : Int} {f g : Row}

theorem plus (n : Nat) (f g : Row) :
    sum n (fun i => f i+g i)=sum n f+sum n g := by
  induction n <;> simp_all only [sum] <;> omega

theorem addMass (k : Nat) (f g : Row) :
    mass k (fun i => f i+g i)=mass k f+mass k g := by
  simp only [mass,Int.mul_add,plus]

theorem subMass (k : Nat) (f g : Row) :
    mass k (fun i => f i-g i)=mass k f-mass k g := by
  simp only [mass,Int.mul_sub,sub]

theorem one (k : Nat) (T : Int) (f : Row) : forecast k T f 1=mass k f := by
  apply ext
  intro i _
  simp [Int.mul_comm,Int.pow_succ]; grind

theorem rowBlind (k : Nat) (T : Int) (b) (p : b<k+1) :
    forecast (k+1) T (alt (k+1)) b=0 := by
  have e : forecast (k+1) T (alt (k+1)) b=
      T^b*sum (k+2) (alt (k+1))-moment (k+2) T (alt (k+1)) b := by
    unfold forecast moment
    rw [← times,← sub]
    apply ext
    intro _ _
    grind
  rw [e,invisible _ _ _ p,horizontal]
  simp

def face (k i : Nat) : Int := bin k i

theorem sizeRow (k : Nat) : mass (k+1) (face (k+1))=((k:Int)+1)*2^k := by
  unfold mass
  rw [shift,← rowSum k,← times]
  simp only [Int.natCast_zero,Int.zero_mul,Int.zero_add]
  apply ext
  intro i _
  have t := congrArg (fun n : Nat => (n:Int)) (mark k i)
  simpa [face] using t

theorem magnitude (k i : Nat) : (alt k i).natAbs=bin k i := by
  simp [alt,Int.natAbs_mul,Int.natAbs_pow]

def threshold (k : Nat) : Int := ((k:Int)+2)*2^k

theorem twice (k : Nat) : mass (k+2) (face (k+2))=2*threshold k := by
  rw [sizeRow,Int.pow_succ]
  unfold threshold
  simp only [Int.natCast_add,Int.natCast_one]
  grind

theorem floorMass (p : Valid (k+2) T f) (q : Valid (k+2) T g)
    (h : Match (k+2) T f g (k+1)) (d : ¬ Same (k+2) f g) : threshold k≤T := by
  have a : distinct (k+2) f ≠ distinct (k+2) g := fun e => d (withSize h e)
  let c := distinct (k+2) g-distinct (k+2) f
  have z : 1≤c.natAbs := by unfold c; omega
  have b : mass (k+2) (face (k+2)) ≤ mass (k+2) (fun i => f i+g i) := by
    apply mono
    intro i l
    by_cases e : i=0
    · simp [e]
    apply Int.mul_le_mul_of_nonneg_left _ (by omega)
    have v := congrArg Int.natAbs (ambiguity h i (by omega) (by omega))
    change (f i-g i).natAbs=(c*alt (k+2) i).natAbs at v
    rw [Int.natAbs_mul,magnitude] at v
    have t := Nat.mul_le_mul_right (bin (k+2) i) z
    have := p.1 i (by omega)
    have := q.1 i (by omega)
    change (bin (k+2) i:Int) ≤ f i + g i
    omega
  rw [twice,addMass,p.2,q.2] at b
  omega
#print axioms floorMass
end Occupancy

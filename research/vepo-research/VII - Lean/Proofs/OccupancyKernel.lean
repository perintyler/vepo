import PascalRow
namespace Occupancy
open PairBound
variable {n k b : Nat} {T : Int} {f g : Row}

theorem advance (k b : Nat) (T : Int) :
    moment (k+2) T (alt (k+1)) (b+1)=
    T*moment (k+2) T (alt (k+1)) b+((k:Int)+1)*moment (k+1) (T-1) (alt k) b := by
  have h : moment (k+2) T (alt (k+1)) (b+1)-T*moment (k+2) T (alt (k+1)) b =
      ((k:Int)+1)*moment (k+1) (T-1) (alt k) b := by
    unfold moment
    rw [← times,← sub,shift,← times]
    simp only [Int.natCast_zero,Int.sub_zero,Int.pow_succ]
    have z : alt (k+1) 0*(T^b*T)-T*(alt (k+1) 0*T^b)=0 := by grind
    rw [z,Int.zero_add]
    apply ext
    intro i _
    simp only [Int.natCast_add,Int.natCast_one]
    rw [show T-1-(i:Int)=T-(i+1:Int) by omega]
    have := derivative k i
    grind
  omega

theorem invisible (k : Nat) (T : Int) : Vanish (k+1) T (alt k) k := by
  induction k generalizing T with
  | zero => simp [Vanish]
  | succ k ih =>
    intro b l
    induction b with
    | zero => simp [moment,horizontal]
    | succ b j =>
      rw [advance,j (by omega),ih _ _ (by omega)]
      simp

theorem difference (n : Nat) (T : Int) (f g : Row) (b : Nat) :
    moment n T (fun i => f i-g i) b=moment n T f b-moment n T g b := by
  simp only [moment,Int.sub_mul,sub]

theorem multiple (n : Nat) (T : Int) (f : Row) (b : Nat) (c : Int) :
    moment n T (fun i => c*f i) b=c*moment n T f b := by
  simp only [moment,Int.mul_assoc,times]

theorem kernel (h : Vanish (k+1) T f k) : ∀ i≤k, f i=f 0*alt k i := by
  let g (i) := f i-f 0*alt k i
  have z : g 0=0 := by simp [g,alt,bin]
  have v : Vanish k (T-1) (fun i => g (i+1)) k := by
    intro b l
    have p : moment (k+1) T g b=0 := by
      unfold g
      rw [difference,multiple,invisible k T b l,h b l]
      simp
    unfold moment at *
    rw [shift,z,Int.zero_mul,Int.zero_add] at p
    rw [← p]
    apply ext
    intro i _
    rw [show T-1-(i:Int)=T-↑(i+1:Nat) by omega]
  intro i l
  have eq : g i=0 := by
    cases i with
    | zero => exact z
    | succ i => exact injective v i (by omega)
  unfold g at eq
  omega
#print axioms invisible
#print axioms kernel
end Occupancy

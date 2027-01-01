import Separation
namespace Occupancy
namespace Single
variable {T b j m : Nat} {f : Row}

def tailSum (T j : Nat) (f : Row) :=
  sum (T+1) (fun i => if j≤i then f i else 0)

theorem nil (f : Row) (j : Nat) (p : T<j) : tailSum T j f=0 := by
  have t : sum (T+1) (fun _ => 0)=0 := by simpa using (times (T+1) 0 f)
  unfold tailSum
  apply Eq.trans _ t
  apply ext
  intro i l; simp [show ¬j≤i by omega]

theorem peel (f : Row) (p : j≤T) :
    tailSum T j f=f j+tailSum T (j+1) f := by
  have a := Batch.select j f (T+1)
  simp only [show j<T+1 by omega,↓reduceIte] at a
  unfold tailSum
  rw [← a,← plus]
  apply ext
  intro i l
  by_cases e : j=i
  · subst i; simp [show ¬j+1≤j by omega]
  · by_cases h : j≤i
    · simp [e,h,show j+1≤i by omega]
    · simp [e,h,show ¬j+1≤i by omega]

theorem tailMono {g : Row} (a : ∀ i, j≤i → i≤T → f i≤g i) :
    tailSum T j f≤tailSum T j g := by
  apply mono
  intro i l; split
  · exact a _ (by assumption) (by omega)
  · exact Int.le_refl _

theorem positive (a : ∀ i, j≤i → i≤T → 0≤f i) : 0≤tailSum T j f := by
  have h := tailMono (f:=fun _ => 0) (g:=f) a
  have z : tailSum T j (fun _ => 0)=0 := by simpa [tailSum] using times (T+1) 0 f
  rwa [z] at h

theorem scale (T j : Nat) (f : Row) (c : Int) :
    tailSum T j (fun i => f i*c)=tailSum T j f*c := by
  unfold tailSum
  rw [Int.mul_comm,← times]
  apply ext
  intro i _; split <;> simp [Int.mul_comm]

theorem initial (T : Nat) (f : Row) : tailSum T 1 f=distinct T f := by
  unfold tailSum distinct
  rw [shift]
  simp

theorem weighted (T : Nat) (f : Row) :
    tailSum T 1 (fun i => (i:Int)*f i)=mass T f := by
  apply ext
  intro i l
  by_cases e : i=0
  · simp [e]
  · simp [show 1≤i by omega]

theorem doubles (a : Valid T T f) :
    tailSum T 2 f≤(↑(T/2:Nat):Int) := by
  by_cases e : T=0
  · subst T; rw [nil _ _ (by decide)]; decide
  have u : tailSum T 2 (fun i => f i*2)≤tailSum T 2 (fun i => (i:Int)*f i) := by
    apply tailMono
    intro i h p
    rw [Int.mul_comm]
    exact Int.mul_le_mul_of_nonneg_right (by omega) (a.1 i p)
  rw [scale] at u
  have h := weighted T f
  rw [peel _ (by omega : 1≤T),a.2] at h
  have p := a.1 1 (by omega)
  simp only [Int.natCast_one,Int.one_mul,show (1:Nat)+1=2 by rfl] at h
  omega
#print axioms doubles
end Single
end Occupancy

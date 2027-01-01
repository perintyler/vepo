import CutVolume
namespace CutModel

structure Region where
  pins : SetList
  val : Bits

def Good (fs : List File) (r : Region) := r.pins.Nodup ∧
  Switchable (residual (price fs) r.pins r.val)

def Inside (rs : List Region) (x : Bits) := ∃ r∈rs, Pinned r.pins r.val x

def Cover (fs : List File) (rs : List Region) :=
  (∀ r∈rs, Good fs r) ∧ ∀ x, Inside rs x

def Minimum (E : Signs) (D : SetList) := D.Nodup ∧ Balanced (delete E D) ∧
  ∀ A : SetList, A.Nodup → Balanced (delete E A) → D.length≤A.length

theorem union (xs : List Bits) (r : Region) (rs : List Region) :
    mass xs (Inside (r::rs)) ≤ mass xs (Pinned r.pins r.val)+mass xs (Inside rs) := by
  classical
  have a (x : Bits) : Inside (r::rs) x ↔ Pinned r.pins r.val x ∨ Inside rs x := by
    simp [Inside]
  induction xs with
  | nil => simp [mass]
  | cons x xs ih =>
    unfold mass at *
    by_cases h : Pinned r.pins r.val x <;> by_cases u : Inside rs x <;>
      simp [a x,h,u] <;> omega

variable {D U : SetList} {fs : List File} {rs : List Region}

theorem packing (m : Minimum (signs fs) D) (g : ∀ r∈rs, Good fs r)
    (s : ∀ r∈rs, r.pins ⊆ U) :
    2^D.length * mass (worlds U) (Inside rs) ≤ rs.length * 2^U.length := by
  induction rs with
  | nil =>
    have h : ((worlds U).filter fun _ => false)=[] := by simp [List.filter_eq_nil_iff]
    simp [mass,Inside,h]
  | cons r rs ih =>
    obtain ⟨n,p⟩ := g r (by simp)
    have v := m.2.2 _ n ((pinLaw ..).mp p)
    have a := Nat.mul_le_mul_right (mass (worlds U) (Pinned r.pins r.val))
      (Nat.pow_le_pow_right (by decide : 0<2) v)
    rw [volume _ n (s r (by simp))] at a
    specialize ih (fun t h => g _ (by simp [h])) (fun t h => s _ (by simp [h]))
    have z := Nat.mul_le_mul_left (2^D.length) (union (worlds U) r rs)
    rw [Nat.mul_add] at z
    rw [List.length_cons,Nat.succ_mul]
    omega

theorem lower (m : Minimum (signs fs) D) (h : Cover fs rs) : 2^D.length ≤ rs.length := by
  classical
  let U := rs.flatMap Region.pins
  have s : ∀ r∈rs, r.pins ⊆ U :=
    fun r a _ b => List.mem_flatMap.mpr ⟨r,a,b⟩
  have a := packing m h.1 s
  have e : mass (worlds U) (Inside rs)=2^U.length := by
    unfold mass
    rw [List.filter_eq_self.mpr (fun x _ => decide_eq_true (h.2 x)),population]
  rw [e] at a
  exact Nat.le_of_mul_le_mul_right a (by exact Nat.two_pow_pos _)

#print axioms lower
end CutModel

import CutGadget
namespace CutModel
namespace Selector

def Match (k j : Nat) (x : Bits) := ∀ i<k, x i=j.testBit i
def Good (p q : Bool) := ¬(p=true ∧ q=false)
variable {k i j : Nat} {x : Bits}

theorem eqDist (j : Nat) (x : Bits) (is : List Nat) :
    dist j x is=0 ↔ ∀ i∈is, x i=j.testBit i := by
  induction is with
  | nil => simp [dist]
  | cons i is ih =>
    rw [dist]
    by_cases h : x i=j.testBit i <;> simp [mismatch,h,ih]

theorem eqWord (k j : Nat) (x : Bits) :
    dist j x (List.range k)=0 ↔ Match k j x := by
  simp [eqDist,Match]

theorem unique (p : i<2^k) (q : j<2^k) (r : Match k i x) (s : Match k j x) : i=j := by
  apply Nat.eq_of_testBit_eq
  intro z
  by_cases h : z<k
  · exact (r z h).symm.trans (s z h)
  have u := Nat.pow_le_pow_right (by decide : 0<2) (show k≤z by omega)
  rw [Nat.testBit_lt_two_pow (Nat.lt_of_lt_of_le p u),
      Nat.testBit_lt_two_pow (Nat.lt_of_lt_of_le q u)]

theorem table (p q r s : Bool) (d : Nat) :
    -1≤charge p q r s d ∧ (charge p q r s d<0 → d=0 ∧ Good p q) := by
  cases p <;> cases q <;> cases r <;> cases s <;>
    simp [charge,bit,Good] <;> omega

theorem floor (k j : Nat) (x : Bits) :
    -1≤price (block k j) x ∧ (price (block k j) x<0 →
      Match k j x ∧ Good (x (u k j)) (x (v k j))) := by
  rw [blockLaw,← eqWord]
  exact table ..

theorem inactive (h : ¬Match k j x) : 0≤price (block k j) x :=
  Int.le_of_not_gt (fun n => h ((floor ..).2 n).1)

#print axioms floor
end Selector
end CutModel

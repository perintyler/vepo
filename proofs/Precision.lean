import OneForecast
namespace Occupancy
namespace Single
variable {T b j m : Nat} {f : Row}

open Batch

def even : List Nat := [0,0,1,1]
def skew : List Nat := [0,0,0,1]

theorem formulas (b : Nat) :
    occupancy even b=2*(4:Int)^b-2*2^b ∧
    occupancy skew b=2*(4:Int)^b-3^b-1 := by
  rw [inclusion,inclusion]
  have e : Cache.pack id even=[0,1] := by simp [even,Cache.pack]
  have s : Cache.pack id skew=[0,1] := by simp [skew,Cache.pack]
  rw [e,s]
  change (4:Int)^b-2^b+(4^b-2^b+0)=_ ∧ (4:Int)^b-1^b+(4^b-3^b+0)=_
  simp [Int.one_pow]
  omega

theorem distinctProfiles : ¬Same 4 (profile even) (profile skew) := by
  intro h
  have v := sameForecast h 4 2
  change forecast even.length even.length _ _=forecast skew.length skew.length _ _ at v
  rw [matchesDraws (trivialBound even),matchesDraws (trivialBound skew),
    (formulas _).1,(formulas _).2] at v
  contradiction

theorem close (p : Nat) :
    let b := 4*(p+2)
    Enough 4 b ∧ occupancy even b≠occupancy skew b ∧
      ∀ xs∈[even,skew], (occupancy xs b*2^p)/(4:Int)^b=2*2^p-1 := by
  intro b
  have a : Enough 4 b := large (m:=p+2) (by decide)
    (Nat.lt_of_lt_of_le (by decide : 4/2+1<2^2)
      (Nat.pow_le_pow_right (by decide) (by omega))) (Nat.le_refl _)
  refine ⟨a,fun e => distinctProfiles ((singleLaw even skew rfl rfl a).mp e),?_⟩
  have v : (2:Nat)*3^b*2^p<4^b := by
    change 2*3^(4*(p+2))*2^p<4^(4*(p+2))
    have z := Nat.pow_le_pow_left (by decide : 2*3^4 ≤ 4^4) (p+2)
    rw [Nat.mul_pow,← Nat.pow_mul,← Nat.pow_mul,Nat.pow_add 2 p 2] at z
    have h := Nat.mul_pos (Nat.pow_pos (by decide : 0<2) (n:=p))
      (Nat.pow_pos (by decide : 0<3) (n:=4*(p+2)))
    rw [Nat.mul_comm _ (2^p),← Nat.mul_assoc, Nat.mul_comm (2^p) 2, Nat.mul_assoc]
    rw [Nat.mul_comm (2^p) _,Nat.mul_assoc] at z
    omega
  have k : (2:Int)*3^b*2^p<4^b := by simpa using Int.ofNat_lt.mpr v
  have l : 0<(2:Int)^b := by simpa using Int.ofNat_lt.mpr (Nat.two_pow_pos b)
  have m : (2:Int)^b≤3^b := by
    simpa using Int.ofNat_le.mpr (Nat.pow_le_pow_left (by decide : 2≤3) b)
  have r : 0<(2:Int)^p := by simpa using Int.ofNat_lt.mpr (Nat.two_pow_pos p)
  have u : 0<(4:Int)^b := by simpa using Int.ofNat_lt.mpr (Nat.pow_pos (by decide : 0<4) (n:=b))
  intro xs h
  have t : 0<2*(4:Int)^b-occupancy xs b ∧ 2*(4:Int)^b-occupancy xs b≤2*3^b := by
    simp only [List.mem_cons,List.not_mem_nil,or_false] at h
    rcases h with rfl|rfl
    · rw [(formulas _).1]; omega
    · rw [(formulas _).2]; omega
  have pos := Int.mul_pos t.1 r
  have lt := Int.lt_of_le_of_lt (Int.mul_le_mul_of_nonneg_right t.2 (Int.le_of_lt r)) k
  apply (Int.ediv_eq_iff_of_pos u).mpr
  grind

#print axioms close
end Single
end Occupancy

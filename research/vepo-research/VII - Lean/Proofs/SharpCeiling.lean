import SharpRows
namespace Envelope
namespace Copies
variable {L D m : Nat}

theorem rangeAll (h : 0 < m) (u : L < D) :
    Spread (sparse L D) (sample m) L D := by
  intro c t x a
  have y := sparseDist (L:=L) (D:=D) (sampleMem a)
  rcases (twoCommon h).mp t with rfl|rfl
  · rw [y.1];split <;> omega
  rw [y.2];split <;> omega

theorem sparseWinner (h : 0 < m) (u : L < D) : Picks (sparse L D) (sample m) 0 := by
  rw [pick (by simp [sample];omega)]
  refine ⟨(twoCommon h).mpr (.inl rfl),fun c t => ?_⟩
  have := Nat.mul_lt_mul_of_pos_left u h
  obtain ⟨l,r⟩ := sparseTotals L D m
  rcases (twoCommon h).mp t with rfl|rfl <;> unfold Before <;> omega

theorem sharpCeiling (h : 0 < m) (u : L < D) (k : Nat) :
    Switch (sparse L D) (sample m) 0 k ↔ m*(D-L) ≤ k := by
  have a := sparseWinner h u
  have y : need (sparse L D) (sample m) 0 1 = m*(D-L) := by
    have := sparseTotals L D m
    unfold need
    rw [Nat.mul_sub]
    simp only [ite_eq_left (by decide : 0 ≤ 1)]
    omega
  rw [concentrate a]
  constructor
  · rintro ⟨x,t,p⟩
    obtain ⟨c,g,z⟩ := (repeatPrice a t).mp p
    rcases (twoCommon h).mp g with rfl|rfl
    · have := positive a g
      simp [gain] at z
      omega
    have one : gain (sparse L D) 0 1 x ≤ 1 := by
      have e := sparseDist (L:=L) (D:=D) (sampleMem t)
      unfold gain
      rw [e.1,e.2]
      split <;> omega
    have := Nat.mul_le_mul_left k one
    rw [Nat.mul_one] at this
    omega
  intro l
  have mem : 2 ∈ sample m := by simp [sample]
  refine ⟨2,mem,(repeatPrice a mem).mpr ⟨1,(twoCommon h).mpr (.inr rfl),?_⟩⟩
  have z := sparseDist (L:=L) (D:=D) (Nat.le_refl 2)
  unfold gain
  rw [z.1,z.2,y]
  simpa using l

#print axioms sharpCeiling
end Copies
end Envelope

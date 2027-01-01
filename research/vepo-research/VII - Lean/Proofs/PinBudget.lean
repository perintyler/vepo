import SelectParts
namespace Pins
namespace Trade
variable {ps : List Part} {r n : Nat}

/-- Extract the same amount of fixed-edge credit using a fixed subset.
    Its tree size times the covered witness count cannot exceed the population. -/
theorem extract (R : Input (Space ps) → Prop) (h : 0 < count R (sample ps)) :
    ∃ c, Choice ps (credit (whole ps) R) c ∧
      c * count R (sample ps) ≤ (sample ps).length := by
  induction ps with
  | nil =>
    exact ⟨1,.empty,by rw [Nat.one_mul];exact bounded _ _⟩
  | cons p ps ih =>
    rw [sample] at h
    obtain ⟨a,b⟩ := projections h
    obtain ⟨c,q,z⟩ := ih (second R) b
    have m := rectangle R (pool p) (sample ps)
    rw [whole,creditJoin,repeatCredit,rise,sample]
    by_cases f : credit p.G (first R) = 0
    · rw [f,Nat.mul_zero,Nat.zero_add]
      refine ⟨c,.skip p q,?_⟩
      have l : count (first R) (pool p) ≤ p.n := by rw [← poolSize]; exact bounded _ _
      calc
        _ ≤ c * (p.n * count (second R) (sample ps)) :=
          Nat.mul_le_mul_left _ (Nat.le_trans m (Nat.mul_le_mul_right _ l))
        _ = p.n * (c * count (second R) (sample ps)) := Nat.mul_left_comm _ _ _
        _ ≤ _ := Nat.mul_le_mul_left _ z
    · have u := unitBound p _ a
      have e : credit p.G (first R) = 1 := by omega
      have l := exclusive p (first R) (by omega)
      rw [e,Nat.mul_one]
      refine ⟨p.n*c,.take p q,?_⟩
      rw [Nat.mul_assoc]
      exact Nat.mul_le_mul_left _ (Nat.le_trans
        (Nat.mul_le_mul_left _ (Nat.le_trans m (by
          simpa only [Nat.one_mul] using Nat.mul_le_mul_right (count (second R) (sample ps)) l))) z)

def SampleCover (ps : List Part) (r n : Nat) :=
  ∃ R : Nat → Input (Space ps) → Prop, ∀ x, x ∈ sample ps →
    ∃ i, i < n ∧ R i x ∧ r ≤ credit (whole ps) (R i)

def Budget (ps : List Part) (r n : Nat) :=
  ∃ v c, Choice ps v c ∧ r ≤ v ∧ c ≤ n

theorem select (p : SampleCover ps r n) : Budget ps r n := by
  obtain ⟨R,h⟩ := p
  let S := fun i x => R i x ∧ r ≤ credit (whole ps) (R i)
  obtain ⟨j,_,b⟩ := pigeon (k:=n) S _ (populated ps) h
  have pos := populated ps
  have m : 0 < count (S j) (sample ps) := by
    by_cases z : count (S j) (sample ps) = 0
    · rw [z,Nat.mul_zero] at b; omega
    omega
  obtain ⟨x,_,_,d⟩ := counted.mp m
  have s : count (S j) (sample ps) ≤ count (R j) (sample ps) :=
    more (fun _ _ e => e.1)
  have a := Nat.lt_of_lt_of_le m s
  obtain ⟨c,u,w⟩ := extract (R j) a
  have l := Nat.le_trans w (Nat.le_trans b (Nat.mul_le_mul_left n s))
  exact ⟨_,c,u,d,Nat.le_of_mul_le_mul_right l a⟩

theorem attain (p : Budget ps r n) :
    ∃ t, Closes (whole ps) r t ∧ leaves t ≤ n := by
  obtain ⟨v,c,h,d,b⟩ := p
  obtain ⟨t,u,e⟩ := construct h
  exact ⟨t,fun x => Nat.le_trans d (u x),by omega⟩

theorem complete (p : ∃ t, Closes (whole ps) r t ∧ leaves t ≤ n) :
    Covers (whole ps) r n := by
  obtain ⟨t,h,b⟩ := p
  refine ⟨fun i x => index x t=i,fun x => ⟨_,Nat.lt_of_lt_of_le (address x t) b,rfl⟩,?_⟩
  intro i _
  by_cases u : ∃ x, index x t=i
  · obtain ⟨x,rfl⟩ := u
    exact h x
  exact Nat.le_trans (h (fun _ => false)) (subset (fun y a => False.elim (u ⟨y,a⟩)))

theorem restrict (p : Covers (whole ps) r n) : SampleCover ps r n := by
  obtain ⟨R,v,u⟩ := p
  refine ⟨R,fun x _ => ?_⟩
  obtain ⟨i,h,m⟩ := v x
  exact ⟨i,h,m,u i h⟩

theorem law : (SampleCover ps r n ↔ Budget ps r n) ∧
    (Covers (whole ps) r n ↔ Budget ps r n) ∧
    ((∃ t, Closes (whole ps) r t ∧ leaves t ≤ n) ↔ Budget ps r n) :=
  ⟨⟨select,fun b => restrict (complete (attain b))⟩,
    ⟨fun h => select (restrict h),fun b => complete (attain b)⟩,
    ⟨fun h => select (restrict (complete h)),attain⟩⟩

#print axioms extract
#print axioms select
#print axioms law
end Trade
end Pins

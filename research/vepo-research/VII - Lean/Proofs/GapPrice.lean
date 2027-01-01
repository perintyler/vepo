import PinBudget
namespace Pins
namespace Trade
open Lines

def best (ps : List Part) := 3*(whole ps).length + 2*weight ps

theorem optimum (ps : List Part) :
    (∀ x, best ps ≤ total x (whole ps)) ∧ ∃ x, total x (whole ps) = best ps := by
  constructor
  · intro x
    rw [best,identity]
    have := minimum ps x
    omega
  · have s := populated ps
    obtain ⟨x,m⟩ := List.exists_mem_of_length_pos s
    exact ⟨x,by rw [best,identity,sharpInput x m]⟩

def Gap (ps : List Part) (d n : Nat) :=
  ∃ R : Nat → Input (Space ps) → Prop, ∀ x, total x (whole ps) = best ps →
    ∃ i, i < n ∧ R i x ∧ ∃ y, total y (whole ps) ≤
      3*(whole ps).length + 2*credit (whole ps) (R i) + d

variable {ps : List Part} {n r d : Nat}

theorem slack : Gap ps d n ↔ Budget ps (weight ps - d/2) n := by
  obtain ⟨low,y,w⟩ := optimum ps
  constructor
  · rintro ⟨R,h⟩
    apply select
    refine ⟨R,fun x m => ?_⟩
    obtain ⟨i,b,u,z,v⟩ := h x (by rw [identity,best,sharpInput x m])
    have l := low z
    unfold best at l
    exact ⟨i,b,u,by omega⟩
  · intro b
    obtain ⟨R,h,c⟩ := complete (attain b)
    refine ⟨R,fun x _ => ?_⟩
    obtain ⟨i,l,a⟩ := h x
    have := c i l
    unfold best at w
    exact ⟨i,l,a,y,by omega⟩

theorem step {p : Part} : Budget (p::ps) r n ↔
    Budget ps r n ∨ Budget ps (r-p.w) (n/p.n) := by
  constructor
  · rintro ⟨v,c,h,l,b⟩
    cases h with
    | skip p a => exact .inl ⟨_,_,a,l,b⟩
    | take p a =>
      rw [Nat.mul_comm] at b
      exact .inr ⟨_,_,a,by omega,(Nat.le_div_iff_mul_le p.pos).mpr b⟩
  · rintro (⟨v,c,h,l,b⟩|⟨v,c,h,l,b⟩)
    · exact ⟨_,_,.skip p h,l,b⟩
    · exact ⟨_,_,.take p h,by omega,by rw [Nat.mul_comm]; exact (Nat.le_div_iff_mul_le p.pos).mp b⟩

theorem emptyLaw : Budget [] r n ↔ r=0 ∧ 0 < n := by
  constructor
  · rintro ⟨_,_,h,l,b⟩
    cases h
    omega
  · rintro ⟨rfl,b⟩
    exact ⟨0,1,.empty,Nat.le_refl _,b⟩

def fits : List Part → Nat → Nat → Bool
  | [], r, n => decide (r=0 ∧ 0<n)
  | p::ps, r, n => fits ps r n || fits ps (r-p.w) (n/p.n)

theorem decideGap : fits ps (weight ps - d/2) n = true ↔ Gap ps d n := by
  rw [slack]
  generalize weight ps - d/2 = r
  induction ps generalizing r n with
  | nil => simp [emptyLaw,fits]
  | cons p ps ih => simp only [step,fits,Bool.or_eq_true,ih]

#print axioms slack
#print axioms step
#print axioms decideGap
end Trade
end Pins

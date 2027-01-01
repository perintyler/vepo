import LongTable
namespace Envelope
namespace Length
open Copies
variable {I : Nat → Prop} {H G : Row} {E : Extension} {B d k m i j n : Nat} {w : Word}

theorem star (ix : i<d) : row k d i (2*d) n ↔ n=k+1 := by
  constructor
  · rintro ⟨_,(⟨a,_⟩|⟨_,e⟩|⟨_,_,e,_⟩)⟩ <;> omega
  exact fun e => ⟨ix,.inr (.inl ⟨rfl,e⟩)⟩

theorem side (ix : i<d) (a : j<d) : row k d i (d+j) n ↔ n=price k j i := by
  constructor
  · rintro ⟨_,(⟨e,_⟩|⟨e,_⟩|⟨y,_,e,h⟩)⟩
    · omega
    · omega
    rwa [show j=y by omega]
  exact fun e => ⟨ix,.inr (.inr ⟨j,a,rfl,e⟩)⟩

theorem baseCost (ix : i<d) : dist (row k d) i (2*d) = k+1 :=
  Prefix.distIs ((star ix).mpr rfl) (fun _ t => Nat.le_of_eq ((star ix).mp t).symm)

theorem rivalCost (ix : i<d) (a : j<d) : dist (row k d) i (d+j) = price k j i :=
  Prefix.distIs ((side ix a).mpr rfl) (fun _ t => Nat.le_of_eq ((side ix a).mp t).symm)

theorem difference (o : Over (· < d) w) (a : j<d) :
    cost (row k d) w (d+j) + k*tally w j = cost (row k d) w (2*d) + w.count j := by
  induction w with
  | nil => simp [tally,cost]
  | cons x w ih =>
    have ix := o x (by simp)
    have z := ih (fun _ t => o _ (List.mem_cons_of_mem _ t))
    change dist (row k d) x (d+j) + cost (row k d) w (d+j) + _ =
      dist (row k d) x (2*d) + cost (row k d) w (2*d) + _
    rw [baseCost ix,rivalCost ix a,List.count_cons]
    by_cases h : x<j
    · have t : tally (x::w) j = tally w j+1 := by simp [tally,h]
      rw [t,Nat.mul_succ]
      simp only [price,h,ite_true,beq_iff_eq];split <;> omega
    have t : tally (x::w) j = tally w j := by simp [tally,h]
    rw [t]
    simp only [price,h,ite_false,beq_iff_eq]
    split <;> omega

theorem necessary (o : Over (· < d) w) (p : Picks (row k d) w (2*d)) : Forced k d w := by
  intro j a
  have viable : Common (row k d) w (d+j) := fun _ t => ⟨_,(side (o _ t) a).mpr rfl⟩
  have := ((pick p.1).mp p).2 _ viable
  have := difference (k:=k) o a
  unfold Before at *
  omega

#print axioms difference
#print axioms necessary
end Length
end Envelope

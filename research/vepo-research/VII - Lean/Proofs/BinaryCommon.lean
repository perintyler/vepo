import BinarySplit
namespace Envelope
namespace HistoryBinary
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface

def common : Nat → Nat
  | 0 => 1
  | B+1 => Nat.lcm (common B) (B+1)

theorem pos (B : Nat) : 0<common B := by
  induction B with
  | zero => exact Nat.zero_lt_one
  | succ B ih => exact Nat.lcm_pos ih (by omega)

theorem divides (p : 0<d) (l : d≤B) : d∣common B := by
  induction B with
  | zero => omega
  | succ B ih =>
    by_cases e : d=B+1
    · subst d;exact Nat.dvd_lcm_right _ _
    exact Nat.dvd_trans (ih (by omega)) (Nat.dvd_lcm_left _ _)

theorem leastCommon (a : ∀ d, 0<d → d≤B → d∣n) : common B∣n := by
  induction B with
  | zero => exact Nat.one_dvd _
  | succ B ih => exact Nat.lcm_dvd (ih fun d p l => a d p (by omega)) (a _ (by omega) (by omega))

def Uniform (P : Policy) (d : Nat) := ∀ w, P w → Mixed w → Valid w d

theorem combine (s : Short (Splits P) B) : Uniform P (common B) := by
  intro w p m i
  by_cases t : i∈w
  · obtain ⟨v,l,a,r⟩ := s _ ⟨w,p,m,i,t,rfl⟩ (splitMixed m t)
    have e := r 1
    rw [flagged,List.length_map] at e
    obtain ⟨c,b⟩ := divides l a
    refine ⟨v.count 1*c,?_⟩
    rw [b,← Nat.mul_assoc,e,Nat.mul_assoc,Nat.mul_assoc,Nat.mul_comm c]
  rw [List.count_eq_zero_of_not_mem t,Nat.mul_zero]
  exact Nat.dvd_zero _

theorem uniformShort (p : 0<d) (s : Uniform P d) : Short P d := by
  intro w t m
  obtain ⟨v,l,h⟩ := (exactSize (positive m)).mp (s w t m)
  exact ⟨v,by omega,by omega,h⟩

#print axioms divides
#print axioms leastCommon
#print axioms combine
#print axioms uniformShort
end HistoryBinary
end Envelope

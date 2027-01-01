import LossBatch
namespace Envelope
namespace FixedLoss
open PairOracle
variable {Q R α : Type} {k e m a b i j n : Nat} {F : Nat → α}

theorem optimum (m : Nat) (F : Nat → α) (e k : Nat) :
    Bounded m (Target.observe m) F e k ↔
      need (Target.active m F).length (e+1) ≤ k := by
  rw [same]
  constructor
  · rintro ⟨ps,h,l⟩
    have u := (covered ps).mp ((distance _ _).mp h)
    exact Nat.le_trans (capacity u (List.Nodup.sublist List.filter_sublist List.nodup_range')) l
  intro z
  obtain ⟨c,f⟩ := batchLaw (e+1) (Target.active m F)
  exact ⟨_,(distance _ _).mpr ((covered _).mpr c),Nat.le_trans (Nat.le_of_eq f) z⟩

theorem adaptive (m : Nat) (F : Nat → α) (e k : Nat) :
    Retry.Achievable m (Target.observe m) (fun _ => True) F e k ↔
    Retry.price (((Target.active m F).length+1)/2) e ≤ k := by
  rw [Retry.exact]
  have f (n : Nat) : Retry.price n e ≤ k ↔ n ≤ k-e := by
    unfold Retry.price;split <;> omega
  rw [f,← Target.withoutAdvice]
  constructor
  · rintro ⟨t,h⟩
    exact ⟨_,fun a v => h a v trivial⟩
  rintro ⟨t,h⟩
  exact ⟨_,fun a v _ => h a v⟩

theorem identity (m : Nat) : (Target.active m id).length=m := by
  have u : Target.active m id = PrivateQuery.labels m := List.filter_eq_self.mpr (by
    intro i p;simp only [decide_eq_true_eq];exact Nat.ne_of_gt (PrivateQuery.listed.mp p).1)
  rw [u,PrivateQuery.labels,List.length_range']

theorem separation (e k : Nat) :
    let m := 2*(e+1)
    (Bounded m (Target.observe m) id e k ↔ (e+1)*(e+1) ≤ k) ∧
    (Retry.Achievable m (Target.observe m) (fun _ => True) id e k ↔ 2*e+1 ≤ k) := by
  simp only [optimum,adaptive,identity,need,Retry.price,Nat.mul_assoc]
  have l : e+1 ≤ (e+1)*(e+1) := Nat.le_mul_of_pos_left _ (by omega)
  split <;> split <;> omega

#print axioms optimum
#print axioms separation
end FixedLoss
end Envelope

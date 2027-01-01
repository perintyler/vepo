import DoubleScan
namespace Envelope
namespace DoubleQuery
open QueryDAG Transcript Pool
variable {m a b i j k x y n : Nat} {w : Word} {q : Q} {E : Extension}

theorem scanLaw (out : Word) (l : k≤m) :
    j ∈ readout (observe m a) (scan m k out) ↔
      ∃ i, j=sink m i ∧ (i ∈ out ∨ Scalar.privateID k i ∧ a≠i) := by
  induction k using Nat.strongRecOn generalizing out with
  | ind k ih =>
    match k with
    | 0 => simp [scan,readout,Scalar.privateID,eq_comm,and_comm];grind
    | 1 =>
      rw [scan,readout,readout,List.mem_map]
      apply exists_congr
      intro i
      rw [memPush,singleHit l]
      unfold Scalar.privateID
      grind
    | k+2 =>
      obtain ⟨_,r,s⟩ := answers (show Pair m (k+1) (k+2) by unfold Pair;omega) a
      rw [scan,readout,ih k (by omega) _ (by omega)]
      apply exists_congr
      intro i
      simp only [memPush,r,s,Scalar.privateID]
      grind

noncomputable def fixed (m : Nat) : Strategy := fun _ _ => scan m m [Scalar.A m]

theorem upperBound (l : 0<m) : Accurate m (fixed m) ∧
    ∀ a, (trace (observe m a) (run (fixed m) m a)).length = (m+1)/2 := by
  constructor
  · intro a _ i
    rw [run,fixed,scanLaw _ (Nat.le_refl _),minima l]
    simp only [List.mem_singleton,Scalar.names l]
  exact fun a => length _ _ _ _

theorem optimum (l : 0<m) (k : Nat) :
    (∃ f : Strategy, Accurate m f ∧
      ∀ a ≤ m, (trace (observe m a) (run f m a)).length ≤ k) ↔ (m+1)/2 ≤ k := by
  constructor
  · rintro ⟨f,h,y⟩
    have := lowerBound l h
    have := y _ (Nat.zero_le _)
    omega
  exact fun h => ⟨_,(upperBound l).1,fun a _ => by rw [(upperBound l).2 a];exact h⟩

theorem withoutAdvice (l : 0<m) (k : Nat) :
    (∃ t : Tree Q Result Word, ∀ a ≤ m,
      (∀ i, i ∈ readout (observe m a) t ↔ Goal m a i) ∧
      (trace (observe m a) t).length ≤ k) ↔ (m+1)/2 ≤ k := by
  constructor
  · rintro ⟨t,b⟩
    exact (optimum l k).mp ⟨fun _ _ => t,fun a h => (b a h).1,fun a h => (b a h).2⟩
  intro h
  exact ⟨scan m m [Scalar.A m],fun a y =>
    ⟨(upperBound l).1 a y,by rw [length];exact h⟩⟩

#print axioms optimum
#print axioms withoutAdvice
end DoubleQuery
end Envelope

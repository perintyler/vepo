import PoolWinner
namespace Envelope
namespace Pool
open Copies Cells QueryDAG Transcript
variable {I : Nat → Prop} {E : Extension} {H G : Row}
variable {m a i j n x y : Nat} {w : Word}

theorem nontrivial (l : 0<m) {f : Plan} (c : Correct m f) :
    1 ≤ (trace (shallow m 0) (seek f m 0)).length := by
  have h : readout (shallow m 0) (seek f m 0) ≠ readout (shallow m 1) (seek f m 0) := by
    have v := (c 0 (Nat.zero_le _) (sink m 1)).mpr ((BinaryQuery.sinkLaw l).mpr
      (.inr ⟨⟨by decide,l⟩,by decide⟩))
    intro e
    have z : seek f m 1=seek f m 0 := by rw [seek,binaryFree,seek]
    rw [e,← z] at v
    have t := (BinaryQuery.sinkLaw l).mp ((c 1 l _).mp v)
    unfold Scalar.A at t
    omega
  cases e : seek f m 0 with
  | ask => simp [trace]
  | stop => rw [e] at h;exact (h rfl).elim

theorem oneOptimal (l : 0<m) (k : Nat) :
    (∃ f : Plan, Correct m f ∧
      ∀ a ≤ m, (trace (shallow m a) (seek f m a)).length ≤ k) ↔ 1 ≤ k := by
  constructor
  · rintro ⟨f,h,y⟩
    exact Nat.le_trans (nontrivial l h) (y _ (Nat.zero_le _))
  exact fun h => ⟨_,works l,fun _ _ => h⟩

#print axioms oneOptimal
end Pool
end Envelope

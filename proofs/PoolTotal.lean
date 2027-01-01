import PoolChild
namespace Envelope
namespace Pool
open Copies Cells QueryDAG Transcript
variable {I : Nat → Prop} {E : Extension} {H G : Row}
variable {m a i j n x y : Nat} {w : Word}

def candidate (m i : Nat) := i=Scalar.A m ∨ i=Scalar.B m ∨ Scalar.privateID m i

theorem topCost (l : 0<m) (h : candidate m i) :
    Path (join m) (BinaryQuery.data m a) (top m) (sink m i) n ↔
      n=if BinaryQuery.right m a i then 2 else 3 := by
  have s : sink m i ≠ top m := by
    unfold candidate Scalar.A Scalar.B Scalar.privateID at h
    unfold sink top N
    omega
  rw [splitTop]
  constructor
  · rintro (⟨e,_⟩|⟨j,p,k,g,rfl⟩)
    · contradiction
    obtain ⟨v,b⟩ := eligible p
    have u := ((BinaryQuery.atSink v).mp g).2
    rw [u,b]
    simp [BinaryQuery.fee,Nat.ne_of_gt p.1];split <;> rfl
  intro e
  have k : ∃ j, Scalar.privateID m j ∧ (i=Scalar.A m ∨ i=Scalar.B m ∨
      Scalar.privateID m i ∧ j=i) := by
    rcases h with g|g|g
    · exact ⟨1,⟨by decide,l⟩,.inl g⟩
    · exact ⟨1,⟨by decide,l⟩,.inr (.inl g)⟩
    exact ⟨i,g,.inr (.inr ⟨g,rfl⟩)⟩
  obtain ⟨j,p,t⟩ := k
  obtain ⟨v,b⟩ := eligible p
  refine .inr ⟨j,p,_,(BinaryQuery.atSink v).mpr
    ⟨⟨v,inside v,by rw [b];grind⟩,rfl⟩,?_⟩
  rw [e,b]
  simp [BinaryQuery.fee,Nat.ne_of_gt p.1];split <;> rfl

theorem total (l : 0<m) (h : candidate m i) :
    Sum (Path (join m) (BinaryQuery.data m a)) [0,top m,top m] (sink m i) n ↔
      n=if BinaryQuery.right m a i then 6 else 7 := by
  have s : Separate (vis m) (BinaryQuery.data m a) (join m) :=
    separated (binaryBound m a) (valid m)
  have v : vis m 0 := by unfold vis N;omega
  have z : BinaryQuery.sees m 0 i := by
    refine ⟨v,inside v,?_⟩
    have t : source m 0=0 := by simp [source]
    unfold candidate at h
    grind
  simp only [Sum,fromOld s v,BinaryQuery.atSink v,z,true_and,topCost l h]
  simp [BinaryQuery.fee,source]
  split <;> omega

#print axioms total
end Pool
end Envelope

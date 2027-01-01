import BinaryGraphQuery
namespace Envelope
namespace BinaryQuery
open Copies Cells Pricing SignedFace
variable {m a j x y z i k n : Nat} {w s u v : Word}
open QueryDAG

def amount (m a : Nat) (w : Word) (j : Nat) := w.length +
  if right m a j then Scalar.zeros (QueryDAG.project m w) else Scalar.rest (QueryDAG.project m w)

theorem atSink (l : vis m x) :
    data m a x (sink m j) n ↔ sees m x j ∧ n=fee m a (source m x) j := by
  unfold data vis hub sink at *
  grind

theorem sum (o : Over (vis m) w) : Sum (data m a) w (sink m j) n ↔
    (∀ x ∈ w, sees m x j) ∧ n=amount m a w j := by
  induction w generalizing n with
  | nil => simp [Sum,amount,QueryDAG.project,Scalar.zeros,Scalar.rest]
  | cons x w ih =>
    have t : Over (vis m) w := (fun _ l => o _ (List.mem_cons_of_mem _ l))
    have g := o x (by simp)
    have e : amount m a (x::w) j = fee m a (source m x) j + amount m a w j := by
      by_cases z : source m x=0 <;>
        simp [fee,amount,QueryDAG.project,Scalar.zeros,Scalar.rest,z] <;> split <;> omega
    simp only [Sum,ih t,atSink g,e,List.forall_mem_cons]
    grind

theorem shared (d : Mixed w) (h : Sum (data m a) w i n) :
    ∃ j, i=sink m j := by
  obtain ⟨x,p,y,q,e⟩ := d
  obtain ⟨_,b⟩ := common h _ p
  obtain ⟨_,c⟩ := common h _ q
  unfold data vis hub sink at b c
  unfold sink
  grind

theorem globals (o : Over (vis m) w) (j : Nat) (t : j=Scalar.A m ∨ j=Scalar.B m) :
    ∀ x ∈ w, sees m x j :=
  fun x h => ⟨o x h,inside (o x h),by grind⟩

def minimumScore (m : Nat) (w : Word) :=
  w.length + min (Scalar.zeros (QueryDAG.project m w)) (Scalar.rest (QueryDAG.project m w))

theorem scores (o : Over (vis m) w) (d : Mixed w) (a : Nat) :
    (∃ j, Best (data m a) w j (minimumScore m w)) ∧
    (∀ i n, Best (data m a) w i n → n=minimumScore m w) := by
  have exist : ∃ i, Sum (data m a) w i (minimumScore m w) := by
    by_cases z : Scalar.zeros (QueryDAG.project m w) ≤ Scalar.rest (QueryDAG.project m w)
    · exact ⟨_,(sum o).mpr ⟨globals o _ (.inr rfl),by simp [amount,right,minimumScore,Nat.min_eq_left z]⟩⟩
    exact ⟨_,(sum o).mpr ⟨globals o _ (.inl rfl),by
      simp [amount,right,minimumScore,Scalar.A,Scalar.B,show ¬m+1≤m by omega,Nat.min_eq_right (Nat.le_of_not_le z)]⟩⟩
  obtain ⟨j,v⟩ := exist
  have h (i n) (p : Best (data m a) w i n) : n=minimumScore m w := by
    obtain ⟨k,rfl⟩ := shared d p.1
    have l := (sum o).mp p.1
    have e := p.2 _ _ v
    unfold amount at l
    unfold Before at e
    unfold minimumScore at *
    grind
  obtain ⟨i,n,b⟩ := attain v
  exact ⟨⟨i,h i n b ▸ b⟩,h⟩

#print axioms scores
end BinaryQuery
end Envelope

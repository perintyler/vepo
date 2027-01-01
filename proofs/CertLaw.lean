import CertSelect
namespace Envelope
namespace HistoryCertificate
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryDeletion HistoryArtifact HistoryProbe
variable {o : Origin} {p : HistoryArtifact.Packet} {r : Probe}
variable {on detour : Bool}

theorem absent :
    run m n T S=none ↔ ∀ k, HistoryJoin.Tests k m n (listed T) (listed S) := by
  rw [← HistoryArtifact.absent,← (correct (m:=m) (n:=n) (T:=T) (S:=S)).1]
  simp

theorem minimum (t : run m n T S=some (p,r)) :
    HistoryArtifact.Valid m n (listed T) (listed S) p ∧
    Good n S p r ∧ 2≤number p ∧
    (∀ k, HistoryJoin.Tests k m n (listed T) (listed S) ↔ k<number p) ∧
    (∀ k I A B, Failure k m n (listed T) (listed S) I A B → number p≤k) := by
  have a := correct (m:=m) (n:=n) (T:=T) (S:=S)
  have e : HistoryArtifact.run m n T S=some p := by rw [← a.1,t];rfl
  have b := HistoryArtifact.minimum e
  exact ⟨b.1,a.2 p r t,b.2⟩

def atCap (k m n : Nat) (T S : List Word) :=
  (run m n T S).filter fun b => decide (number b.1≤k)

theorem empty : atCap k m n T S=none ↔ HistoryDeletion.Cuts k m n (listed T) (listed S) := by
  rw [HistoryDeletion.cuts,atCap]
  cases t : run m n T S with
  | none => exact iff_of_true rfl (absent.mp t k)
  | some b =>
    obtain ⟨p,r⟩ := b
    rw [(minimum t).2.2.2.1 k]
    simp [Option.filter,Nat.not_le]

theorem found (t : atCap k m n T S=some (p,r)) :
    number p≤k ∧ HistoryArtifact.Valid m n (listed T) (listed S) p ∧
    Good n S p r ∧ (∀ i, HistoryJoin.Tests i m n (listed T) (listed S) ↔ i<number p) := by
  obtain ⟨a,b⟩ := Option.filter_eq_some_iff.mp t
  have z := minimum a
  exact ⟨of_decide_eq_true b,z.1,z.2.1,z.2.2.2.1⟩

#print axioms absent
#print axioms minimum
#print axioms empty
#print axioms found
end HistoryCertificate
end Envelope

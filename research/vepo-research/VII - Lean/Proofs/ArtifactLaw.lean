import ArtifactRun
namespace Envelope
namespace HistoryArtifact
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryDeletion
variable {on detour : Bool}

theorem absent :
    run m n T S=none ↔ ∀ k, HistoryJoin.Tests k m n (listed T) (listed S) := by
  rw [← HistoryBudget.allCaps,← (correct (m:=m) (n:=n) (T:=T) (S:=S)).1]
  simp

theorem minimum {p : Packet} (t : run m n T S=some p) :
    Valid m n (listed T) (listed S) p ∧ 2≤number p ∧
    (∀ k, HistoryJoin.Tests k m n (listed T) (listed S) ↔ k<number p) ∧
    (∀ k I A B, Failure k m n (listed T) (listed S) I A B → number p≤k) := by
  have a := correct (m:=m) (n:=n) (T:=T) (S:=S)
  have e : HistoryBudget.cutoff m n T S=some (number p) := by rw [← a.1,t];rfl
  refine ⟨a.2 p t,(HistoryDeletion.sharp e).1,HistoryBudget.threshold e,?_⟩
  intro k I A B h
  exact Nat.le_of_not_lt fun l =>
    HistoryDeletion.failure.mpr ⟨I,A,B,h⟩ ((HistoryDeletion.threshold e k).mpr l)

def atCap (k m n : Nat) (T S : List Word) :=
  (run m n T S).filter fun p => decide (number p≤k)

theorem empty : atCap k m n T S=none ↔ HistoryDeletion.Cuts k m n (listed T) (listed S) := by
  rw [HistoryDeletion.cuts,atCap]
  cases t : run m n T S with
  | none => exact iff_of_true rfl (absent.mp t k)
  | some p =>
    rw [(minimum t).2.2.1 k]
    simp [Option.filter,Nat.not_le]

theorem found {p : Packet} (t : atCap k m n T S=some p) :
    number p≤k ∧ Failure k m n (listed T) (listed S) (members p.ids) (graph p.high) (graph p.low) := by
  obtain ⟨r,h⟩ := Option.filter_eq_some_iff.mp t
  have l := of_decide_eq_true h
  exact ⟨l,⟨p.ids,l,fun _ q => q⟩,(counter (minimum r).1).2⟩

#print axioms absent
#print axioms minimum
#print axioms empty
#print axioms found
end HistoryArtifact
end Envelope

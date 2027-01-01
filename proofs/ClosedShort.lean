import ClosedKey
namespace Envelope
namespace HistoryClosed
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown HistoryReachFree
variable {F f D : Nat → Nat} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

variable {on : Bool}

def single (on : Bool) (x y : Nat) := x=0 ∧ y=1 ∧ on=true

theorem valid : Rewire.Box Visible (single on) 2 ∧ DAG (single on) ∧ Closed Visible (single on) := by
  refine ⟨?_,?_,?_⟩
  · constructor <;> simp only [Visible,single] <;> intros <;> omega
  · intro i n r
    cases r with
    | self => rfl
    | step a p =>
      cases p with
      | self => unfold single at a;omega
      | step b _ => unfold single at a b;omega
  intro i j p e
  unfold Visible;unfold single at e;omega

theorem shortMiss (l : k≤2)
    (r : Best (row Visible (single on)) [x,y] c n) (z : Shows k x c n) : False := by
  obtain ⟨i,j,b,_,e⟩ := HistoryPairCost.split r.1
  have m : x≤c := by
    cases b.2 with
    | self => omega
    | step a t => unfold single at a;omega
  have a : i≠0 := fun u => z.1 ((Rewire.units ..).zero _ _ (u ▸ b)).symm
  unfold Shows HistoryPairRead.length HistoryPairRead.offset at z
  split at z <;> omega

theorem hidden (l : d≤2) :
    Sweep d 2 Visible (row Visible (single true)) (row Visible (single false)) := by
  intro x y p q
  apply (chainLaw (Rewire.cut valid.1) (Rewire.cut valid.1) (Rewire.units ..)
    (Rewire.units ..) p q).mpr
  intro c n z
  exact iff_of_false (fun b => shortMiss l b z) (fun b => shortMiss l b z)

theorem different : ¬Bits 2 Visible (row Visible (single true)) (row Visible (single false)) := by
  intro r
  have p : Visible 0 := by simp [Visible]
  have q : Visible 1 := by simp [Visible]
  have v := valid (on:=true)
  have w := valid (on:=false)
  have z : 0≠1 := by decide
  have b := (detect v.1 v.2.1 p q z).mp (by simp [single])
  have := (detect w.1 w.2.1 p q z).mpr ((r 0 1 p q z).mp b)
  simp [single] at this

#print axioms valid
#print axioms shortMiss
#print axioms hidden
#print axioms different
end HistoryClosed
end Envelope

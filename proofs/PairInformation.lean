import PairPhysical
namespace Envelope
namespace HistoryPairRead
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript
variable {F f D : Nat → Nat} {C lo hi fuel : Nat} {reply : Nat → Bool} {U : Extension}

def Solves (C fuel : Nat) (t : Nat → Nat → Nat → Tree Nat Bool Nat) :=
  ∀ (I : Nat → Prop) H B x y c n reply, Bound I H B → UnitRows I H → Ceiling C I H →
    I x → I y → c≠x → Best H [x,y] c n → Recorded H B x y c C reply →
    readout reply (t x y c)=n ∧ (trace reply (t x y c)).length≤fuel ∧
    ∀ L∈trace reply (t x y c), 1≤L ∧ L≤2*C+1

theorem sufficient (l : 2*C-1≤2^fuel) :
    Solves C fuel (fun x y c => plan C x y c fuel) := by
  intro I H B x y c n reply h u a p q z b r
  apply HistoryPairRead.recover h u p q z b a r
  unfold HistoryPairRead.top bottom
  split <;> omega

theorem realize (l : 2≤n) (e : n≤2*C) :
    ∃ H, Bound Visible H 3 ∧ UnitRows Visible H ∧ Ceiling C Visible H ∧ Best H [0,1] 2 n := by
  let i := n/2
  let j := n-i
  have a : 0<i := by unfold i;omega
  have b : 0<j := by unfold j i;omega
  have u : i≤C := by unfold i;omega
  have v : j≤C := by unfold j i;omega
  refine ⟨HistoryDeep.fork i j,HistoryDeep.bound ..,HistoryDeep.unit a b,?_,?_⟩
  · rintro x c _ ⟨k,t⟩
    apply Nat.le_trans ((Copies.shortest ⟨k,t⟩).2 k t)
    rcases t.2 with ⟨_,rfl⟩|⟨_,rfl⟩
    · omega
    split <;> omega
  exact (show i+j=n by unfold j i;omega) ▸ HistoryDeep.pair i j

def bit (n L : Nat) := decide (n<L-1)

theorem standard (h : Bound Visible H 3) (u : UnitRows Visible H) (b : Best H [0,1] 2 n) :
    Recorded H 3 0 1 2 C (bit n) := by
  intro L l _
  rw [physical h u (by simp [Visible]) (by simp [Visible]) (by decide) b l]
  simp [Before,bit]

theorem necessary {t : Nat → Nat → Nat → Tree Nat Bool Nat} (p : Solves C fuel t) :
    2*C-1≤2^fuel := by
  have h : List.range' 2 (2*C-1) ⊆ Comparator.Search.outcomes fuel (t 0 1 2) := by
    intro n w
    obtain ⟨j,l,rfl⟩ := List.mem_range'.mp w
    obtain ⟨H,h,u,c,b⟩ := HistoryPairRead.realize (C:=C) (n:=2+1*j) (by omega) (by omega)
    obtain ⟨a,s,_⟩ := p _ _ _ _ _ _ _ _ h u c (by simp [Visible]) (by simp [Visible]) (by decide) b
      (standard h u b)
    exact a ▸ Comparator.Search.reaches _ _ s
  simpa using Nat.le_trans ((List.nodup_range' ..).length_le_of_subset h)
    (Comparator.Search.capacity ..)

#print axioms sufficient
#print axioms realize
#print axioms standard
#print axioms necessary
end HistoryPairRead
end Envelope

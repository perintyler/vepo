import EndpointHold
namespace Envelope
namespace HistoryEndpoint
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses
variable {F f D : Nat → Nat} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

theorem bounds {f : Nat → Bool} (p : Known C I B x y y H n f) : 1≤n ∧ n≤C := by
  obtain ⟨_,u,a,i,j,z,b,_⟩ := p
  simpa [bottom,HistoryPairRead.top] using HistoryPairRead.range u i j z b a

theorem tiny (l : C≤1) : HistoryEndpoint.Tests C e d k (fun _ _ => .stop true) := by
  intro I B x y H G n m f g a b
  have := bounds a
  have := bounds b
  have h : n=m := by omega
  simp only [HistoryLosses.Good,h,decide_true]

def one (k x y : Nat) := hold (HistoryPairRead.length x y 1) k false false

theorem two (l : max e d<k) : HistoryEndpoint.Tests 2 e d k (one k) := by
  intro I B x y H G n m f g a b
  obtain ⟨p,q⟩ := bounds a
  obtain ⟨r,s⟩ := bounds b
  let j := HistoryPairRead.length x y 1
  have h : 1≤j ∧ j≤2*2+1 := by unfold j HistoryPairRead.length HistoryPairRead.offset;split <;> omega
  obtain ⟨h₁,u₁,a₁,i,t,z,b₁,r₁⟩ := a
  obtain ⟨h₂,u₂,a₂,_,_,_,b₂,r₂⟩ := b
  have c₁ := HistoryPairRetry.code h₁ u₁ i t z b₁ r₁ h.1 h.2
  have c₂ := HistoryPairRetry.code h₂ u₂ i t z b₂ r₂ h.1 h.2
  have v : (f j=g j) ↔ n=m := by
    rw [c₁,c₂]
    unfold HistoryPairRetry.answer j HistoryPairRead.length
    rcases (show n=1 ∨ n=2 by omega) with rfl|rfl <;>
      rcases (show m=1 ∨ m=2 by omega) with rfl|rfl <;>
      unfold HistoryPairRead.offset <;> split <;> decide
  have eq : decide (n=m)=decide (f j=g j) := by
    apply Bool.eq_iff_iff.mpr
    rw [decide_eq_true_eq,decide_eq_true_eq]
    exact v.symm
  rw [eq]
  exact stored h (.inl (by omega)) (.inl (by omega))

#print axioms bounds
#print axioms tiny
#print axioms two
end HistoryEndpoint
end Envelope

import EndpointKnown
namespace Envelope
namespace HistoryEndpoint
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses
variable {F f D : Nat → Nat} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

def search (C fuel x y : Nat) := HistoryPaired.compare (plan C x y y fuel)

theorem run (cap : C≤2^fuel) {f g : Nat → Bool} (p : Known C I B x y y H n f) (q : Known C I B x y y G t g) :
    readout (both f g) (HistoryEndpoint.search C fuel x y)=decide (n=t) ∧
    (trace (both f g) (HistoryEndpoint.search C fuel x y)).length≤fuel ∧
    ∀ L∈trace (both f g) (HistoryEndpoint.search C fuel x y), 1≤L ∧ L≤2*C+1 := by
  obtain ⟨h,u,a,i,j,z,b,r⟩ := p
  obtain ⟨w,v,l,_,_,_,d,s⟩ := q
  have bound : HistoryPairRead.top C y y<bottom y y+2^fuel := by simp [HistoryPairRead.top,bottom];omega
  obtain ⟨m,o,e⟩ := HistoryPairRead.recover h u i j z b a r bound
  obtain ⟨m',_,_⟩ := HistoryPairRead.recover w v i j z d l s bound
  have t' := shorter (s:=plan C x y y fuel) (f:=f) (g:=g)
  refine ⟨?_,Nat.le_trans t'.length_le o,fun _ y => e _ (t'.subset y)⟩
  apply Bool.eq_iff_iff.mpr
  rw [decide_eq_true_eq]
  constructor
  · intro y
    exact m.symm.trans ((HistoryPaired.positive y).trans m')
  intro y
  apply HistoryPaired.agrees
  intro L o
  have k := e L o
  rw [code h u i j z b r k.1 k.2,code w v i j z d s k.1 k.2,y]


def tester (C e d k x y : Nat) :=
  paired (Retry.repeatAsk false k (HistoryEndpoint.search C (k-(e+d)) x y))

theorem enough (l : C≤2^(k-(e+d))) :
    HistoryEndpoint.Tests C e d k (tester C e d k) := by
  intro I B x y H G n m f g a b
  obtain ⟨v,r,s⟩ := HistoryEndpoint.run l a b
  have z := Retry.retry false _ _ k (e+d) r
  rw [v] at z
  exact HistoryLosses.upper z (HistoryPaired.legal s) (Nat.le_refl _)

#print axioms run
#print axioms enough
end HistoryEndpoint
end Envelope

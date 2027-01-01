import PairedDecision
namespace Envelope
namespace HistoryPaired
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry
variable {F f D : Nat → Nat} {C lo hi fuel e : Nat} {reply : Nat → Bool} {U : Extension}

def Known (C : Nat) (I : Nat → Prop) (B x y c : Nat) (H : Row) (n : Nat) (f : Nat → Bool) :=
  Bound I H B ∧ UnitRows I H ∧ Ceiling C I H ∧ I x ∧ I y ∧ c≠x ∧
    Best H [x,y] c n ∧ Recorded H B x y c C f

def check (C x y c : Nat) := HistoryPaired.compare (strategy C x y c)

theorem run {f g : Nat → Bool} (p : Known C I B x y c H n f) (q : Known C I B x y c G t g) :
    readout (both f g) (HistoryPaired.check C x y c)=decide (n=t) ∧
    (trace (both f g) (HistoryPaired.check C x y c)).length≤depth C ∧
    ∀ L∈trace (both f g) (HistoryPaired.check C x y c), 1≤L ∧ L≤2*C+1 := by
  obtain ⟨h,u,a,i,j,z,b,r⟩ := p
  obtain ⟨w,v,l,_,_,_,d,s⟩ := q
  obtain ⟨m,o,e⟩ := achieves C _ _ _ _ _ _ _ _ h u a i j z b r
  obtain ⟨m',_,_⟩ := achieves C _ _ _ _ _ _ _ _ w v l i j z d s
  have t' := shorter (s:=strategy C x y c) (f:=f) (g:=g)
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

#print axioms run
end HistoryPaired
end Envelope

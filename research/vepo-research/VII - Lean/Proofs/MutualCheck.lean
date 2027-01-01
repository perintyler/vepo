import MutualNeed
namespace Envelope
namespace HistoryMutual
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp
variable {on detour : Bool}

def candidate (d : Nat) (u w : Word) : Bool :=
  decide (width u≤d+width w) &&
    ((decide (0<u.length) && HistorySingle.realizes u w) ||
      HistorySolver.supplies (List.range (min d (width u))) w)

theorem rawLaw (p : 0<w.length) :
    HistorySingle.realizes u w=true ↔ ∃ F, Ratio (u.map F) w := by
  rw [← Bool.not_eq_false,HistorySingle.raw p,HistorySingle.Missing]
  simp

theorem smallLaw (m : Mixed w) : HistorySolver.supplies (List.range d) w=true ↔
    HistoryWidth.Small d w := by
  rw [HistorySolver.suppliesLaw m]
  constructor
  · rintro ⟨v,f,h,F,r⟩
    exact ⟨_,by simpa using positive h,by simpa using faceLe f,r⟩
  rintro ⟨v,p,l,r⟩
  exact generate m p (by rwa [rangeWidth]) r

theorem candidateLaw (m : Mixed w) : candidate d u w=true ↔ Supplies d u w := by
  simp only [candidate,Bool.and_eq_true,Bool.or_eq_true,decide_eq_true_eq,
    rawLaw (positive m),smallLaw m,Supplies,Raw]

theorem reject (p : Targets k P w) (z : T.any (fun u => candidate d u w)=false) :
    ¬Transfer d k 1 1 (listed T) P := by
  intro h
  obtain ⟨u,q,t⟩ := HistoryMutual.necessary h _ p
  exact Bool.false_ne_true (z.symm.trans (List.any_eq_true.mpr ⟨u,q,(candidateLaw p.1).mpr t⟩))

#print axioms rawLaw
#print axioms smallLaw
#print axioms candidateLaw
#print axioms reject
end HistoryMutual
end Envelope

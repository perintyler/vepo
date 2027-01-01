import RegimeRaw
namespace Envelope
namespace HistoryBudget
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect

theorem relay (d : Direct u v) (m : Mixed v) (p : Direct v w) (b : Mixed w) :
    Direct u w := by
  obtain ⟨r,s⟩ := (bothWays d.1 m).mpr d.2
  obtain ⟨x,y⟩ := (bothWays m b).mpr p.2
  exact ⟨d.1,(bothWays d.1 b).mp ⟨HistoryIso.trans b r x,HistoryIso.trans d.1 y s⟩⟩

def images (T S : List Word) := first T (HistorySolver.project (span S) S)

theorem imageLaw : passes k (images T S)=true ↔ HistoryDirect.Images k (listed T) (listed S) := by
  rw [images,firstLaw]
  constructor
  · intro h v q
    have p : Targets (span S) (listed S) v :=
      ⟨q.1,Nat.le_trans (widthLe v) (HistoryLeast.size q),q.2.2⟩
    obtain ⟨a,b⟩ := codeInList p
    have r : Matches v (code v) := ⟨_,.inl rfl,p.1,fun i => v.eraseDups.idxOf i,fun _ => rfl⟩
    have m := hasMixed b
    obtain ⟨u,t,d⟩ := h _ a m (Nat.le_trans (supportLe r) q.2.1)
    exact ⟨u,t,relay d m ⟨m,(bothWays m p.1).mp ⟨b,r⟩⟩ p.1⟩
  exact fun h _ t m l => h _ ⟨m,l,(HistorySolver.member t).2.2⟩

#print axioms relay
#print axioms imageLaw
end HistoryBudget
end Envelope

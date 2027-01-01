import ScheduleCount
namespace Envelope
namespace HistorySchedule
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay

variable {o : Origin}

theorem sizeBound (h : Valid S v o) :
    (appends o v).length≤3*o.original.length+3 := by
  have t := faceLe h.2.1
  have e := congrArg List.length h.2.2
  rw [List.length_map] at e
  have := widthLe o.original
  rw [count h]
  omega

theorem allNew (h : Valid S v o) (p : i∈freshIDs o v) :
    CoverDAG.ceiling v≤i := by
  rcases (freshLaw h).mp p with l|⟨x,_,rfl⟩
  · have e : startAt o v≤i := l.1
    unfold startAt at e
    omega
  change CoverDAG.ceiling v≤tip (startAt o v) (base v) x
  unfold tip startAt
  omega

theorem law (n : ¬Within k (listed T) (listed S)) :
    ∃ v o, HistoryReplay.run k T S=some (record o v) ∧
    HistoryReplay.Certificate k T S v o ∧ Ready v.eraseDups (appends o v) ∧
    (freshIDs o v).Nodup ∧ (∀ i∈freshIDs o v, CoverDAG.ceiling v≤i) ∧
    (appends o v).length=width o.original+2*v.length+3 ∧
    (appends o v).length≤3*o.original.length+3 := by
  obtain ⟨v,o,r,c⟩ := (HistoryReplay.law k T S).2 n
  exact ⟨v,o,r,c,ready c.valid,eachOnce c.valid,fun _ => allNew c.valid,
    count c.valid,sizeBound c.valid⟩

#print axioms sizeBound
#print axioms allNew
#print axioms law
end HistorySchedule
end Envelope

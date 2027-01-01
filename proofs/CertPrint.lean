import CertLaw
namespace Envelope
namespace HistoryCertificate
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryDeletion HistoryArtifact HistoryProbe
variable {o : Origin} {p : HistoryArtifact.Packet} {r : Probe}
variable {on detour : Bool}

theorem parents (h : Good n S p r) (e : (i,v)∈r.schedule) : v.length≤n := by
  obtain ⟨_,E,_,t,_,_,_,a,_⟩ := h.2.1
  obtain ⟨q,l⟩ := (t i v).mp e
  rw [← l]
  exact a i q

theorem both (t : atCap k m n T S=some (p,r)) :
    let I := members p.ids
    let H := row I (graph p.high)
    let G := row I (graph p.low)
    (∀ u∈T, AtMost m I H G u) ∧ r.pattern∈S ∧ ¬AtMost n I H G r.pattern ∧
      (∀ i v, (i,v)∈r.schedule → v.length≤n) ∧
      r.schedule.length≤width r.pattern+7 := by
  obtain ⟨_,h,y,_⟩ := found t
  refine ⟨?_,y.1,HistoryProbe.rejects y.2.1,fun _ _ => parents y,y.2.2⟩
  apply Classical.byContradiction
  intro z
  exact h.2.2.2.2.2.2 (fun a => (z a).elim)

#print axioms parents
#print axioms both
end HistoryCertificate
end Envelope

import LineQuery
namespace Envelope
namespace HistoryLine
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule

open CoverDAG
variable {o : Origin}

theorem ready (h : Valid S v o) (m : Mixed v) : Ready v.eraseDups (schedule o v) := by
  apply order (fun i p => (oldBound v true).visible i (List.mem_eraseDups.mp p))
  · rw [h.2.2]
    exact fun _ p => List.mem_eraseDups.mpr p
  exact picked (mixedFace h m)

theorem count (h : Valid S v o) : (schedule o v).length=width o.original := by
  simpa only [schedule,HistoryTips.schedule,rows,ids,HistoryTips.ids,List.length_map,
    List.length_append,List.length_reverse] using HistoryTips.count h

theorem table (h : Valid S v o) :
    (i,w)∈schedule o v ↔ (next o v).fresh i ∧ (next o v).parents i=w := by
  simp only [schedule,rows,List.mem_map,Prod.mk.injEq]
  rw [next,← listedIDs (subset h.2.1)]
  exact ⟨fun ⟨_,a,e,b⟩ => e ▸ And.intro a b,fun ⟨a,b⟩ => ⟨i,a,rfl,b⟩⟩

def packet (o : Origin) (v : Word) :=
  (v.eraseDups,emit v (owner v) true,emit v (owner v) false,
    schedule o v,o.original,o.selected,query o v,active o v,
    decide (o.selected=o.original),center v)

def single (k : Nat) (T S : List Word) :=
  (shortest k T S).bind fun v => (locate S v).map fun a => packet a v

#print axioms ready
#print axioms count
#print axioms table
end HistoryLine
end Envelope

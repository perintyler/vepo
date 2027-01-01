import TipsQuery
namespace Envelope
namespace HistoryTips
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule

open CoverDAG
variable {o : Origin}

theorem ready (h : Valid S v o) : Ready v.eraseDups (schedule o v) := by
  apply order (fun i p => (oldBound v true).visible i (List.mem_eraseDups.mp p))
  rw [h.2.2]
  exact fun _ p => List.mem_eraseDups.mpr p

theorem count (h : Valid S v o) : (schedule o v).length=width o.original := by
  have t : (ids o.original o.selected (ceiling v)).Nodup :=
    (distinctRows (E:=next o v) (ready h)).1
  have r : (ids o.original o.selected (ceiling v)).Perm
      (o.original.eraseDups.map (tip (ceiling v) 0)) := by
    apply (List.perm_ext_iff_of_nodup t (namedMap (HistoryShape.distinct _ _ _)
      (Arms.distinct _))).mpr
    intro i
    rw [listedIDs (a:=0) (F:=id) (subset h.2.1),List.mem_map]
    simp [fork,eq_comm]
  rw [schedule,rows,List.length_map,r.length_eq,List.length_map,width]

theorem table (h : Valid S v o) :
    (i,w)∈schedule o v ↔ (next o v).fresh i ∧ (next o v).parents i=w := by
  simp only [schedule,rows,List.mem_map,Prod.mk.injEq]
  rw [next,← listedIDs (subset h.2.1)]
  exact ⟨fun ⟨_,a,e,b⟩ => e ▸ And.intro a b,fun ⟨a,b⟩ => ⟨i,a,rfl,b⟩⟩

def packet (o : Origin) (v : Word) :=
  (v.eraseDups,emit v (owner v) true,emit v (owner v) false,
    schedule o v,o.original,o.selected,query o v,active o v,
    decide (o.selected=o.original),center v)

def compact (k : Nat) (T S : List Word) :=
  (shortest k T S).bind fun v => (locate S v).map fun a => packet a v

#print axioms ready
#print axioms count
#print axioms table
end HistoryTips
end Envelope

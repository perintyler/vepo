import CycleCore
namespace Envelope
namespace HistoryAcyclic
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth
variable {on detour : Bool}

theorem noMax (s : Separate I H E) (o : Over (Leaves.Vis I E) w)
    (h : ∀ i j, I i → I j → Reach H i j) (f : Fits d E.fresh) (l : d≤1) :
    ¬Picks (Path E H) (maxima (Path E H) w) c := by
  classical
  rintro ⟨a,n,t⟩
  have u : (maxima (Path E H) w).Nodup := List.filter_sublist.nodup (Arms.distinct _)
  have e : ∃ i ∈ maxima (Path E H) w, I i := by
    apply Classical.byContradiction
    intro b
    have r : Over E.fresh (maxima (Path E H) w) :=
      fun i p => (o i (List.mem_eraseDups.mp (List.mem_filter.mp p).1)).resolve_left
        fun z => b ⟨i,p,z⟩
    have := overCap f r
    rw [nodupWidth u] at this
    omega
  obtain ⟨i,p,j⟩ := e
  obtain ⟨_,r⟩ := Arms.reachable t.1 p
  have b := (s.2 _ _ _ ((fromOld s j).mp r)).2
  obtain ⟨x,q,z⟩ := HistoryReplay.other (x:=i) (mix u a)
  obtain ⟨_,r⟩ := Arms.reachable t.1 q
  obtain ⟨y,_,_,v,g,_⟩ := splitPath s b r
  obtain ⟨_,r⟩ := h y i v j
  exact of_decide_eq_true (List.mem_filter.mp p).2 x
    (List.mem_eraseDups.mp (List.mem_filter.mp q).1) z ⟨_,glue g r⟩

theorem unweighted (r : UnitRows I H) (s : UnitRows I G) (o : Over I w)
    (l : 2≤w.length) (m : ¬ Mixed w) (c : Nat) : Picks H w c ↔ Picks G w c := by
  have t := HistoryInterface.constant r s o (by omega) m
  simp only [Picks,t c]

#print axioms noMax
#print axioms unweighted
end HistoryAcyclic
end Envelope

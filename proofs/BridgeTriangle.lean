import BridgeRows
namespace Envelope
namespace HistoryBridge
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry
variable {on : Bool}

theorem limit (p : Mark w a b) (r : table w a b on x c n) : n≤toll w := by
  rcases (fork p).mp r with h|h
  · exact Nat.le_trans (CoverDAG.lengthBound h) (high p)
  exact Nat.le_of_eq h.2.2

theorem triangle (p : Mark w a b) (q : y∈w) (l : table w a b on x y d)
    (r : table w a b on y c n) : ∃ k, table w a b on x c k ∧ k≤d+n := by
  rcases l.1 with h|⟨rfl,rfl,rfl⟩
  · obtain rfl := selfOnly q h
    exact ⟨_,r,by omega⟩
  suffices ∃ k, table w x y on x c k by
    obtain ⟨k,t⟩ := this
    exact ⟨k,t,Nat.le_trans (limit p t) (Nat.le_add_right _ _)⟩
  rcases r.1 with ⟨_,⟨rfl,_⟩|⟨_,rfl,_⟩|⟨i,t,z,rfl,_⟩⟩|h
  · exact ⟨_,l⟩
  · exact ⟨_,⟨.inl ((centerRow p.1).mpr ⟨rfl,rfl⟩),.inr (.inl p.2.2)⟩⟩
  · exact ⟨_,⟨.inl ((rivalRow p.1 t).mpr rfl),.inr (.inl p.2.2)⟩⟩
  exact (p.2.2 h.1.symm).elim

theorem order (p : Mark w a b) (u : i∈w) (v : j∈w)
    (t : table w a b on i j d) (r : table w a b on j i n) : i=j := by
  rcases t.1 with h|h
  · exact (selfOnly v h).symm
  rcases r.1 with f|f
  · exact selfOnly u f
  exact (p.2.2 (h.1.symm.trans f.2.1)).elim

#print axioms limit
#print axioms triangle
#print axioms order
end HistoryBridge
end Envelope

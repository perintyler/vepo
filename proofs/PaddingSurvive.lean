import PaddingNames
namespace Envelope
namespace HistoryPadding
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases
variable {F f : Nat → Nat} {A C D : Word}

def Live (H : Row) (w : Word) (x : Nat) := ∀ z∈w, z≠x → ¬Reach H z x

theorem inputs (e : u.eraseDups=A++C) (z : Named u (label A B f)) :
    x∈u.map (label A B f) ↔ x∈A.map (tip B 0) ∨ x∈C.map f := by
  rw [← List.mem_eraseDups,HistoryShape.ordered z,applyNames e,List.mem_append]

theorem fresh (h : Bound I H B) (s : v⊆A) (o : Over I (v.map F)) (b : a∈v)
    (e : u.eraseDups=A++C) (z : Named u (label A B f)) (p : C.map f ⊆ v.map F) (t : i∈A) :
    Live (Path (HistoryLine.line A v B a F) H) (u.map (label A B f)) (tip B 0 i) ↔ i∈v := by
  rw [← HistoryLine.survives h s o b t]
  constructor
  · exact fun r _ q => r _ ((inputs e z).mpr (.inl q))
  intro r x m y q
  rcases (inputs e z).mp m with l|l
  · exact r x l y q
  obtain ⟨_,j⟩ := q
  have := (h.row _ _ _ ((fromOld (HistoryLine.sep h) (o x (p l))).mp j)).2
  unfold tip at this
  omega

theorem dead (h : Bound I H B) (r : UnitRows I H) (s : v⊆A) (o : Over I (v.map F))
    (e : u.eraseDups=A++C) (z : Named u (label A B f)) (p : C.map f ⊆ v.map F)
    (t : x∈C.map f) :
    ¬Live (Path (HistoryLine.line A v B a F) H) (u.map (label A B f)) x := by
  intro b
  obtain ⟨i,l,rfl⟩ := List.mem_map.mp (p t)
  have j := o _ (List.mem_map_of_mem l)
  have y := h.visible _ j
  apply b _ ((inputs e z).mpr (.inl (List.mem_map_of_mem (s l)))) (by unfold tip;omega)
  exact ⟨_,(HistoryLine.oldPath h s o l y).mpr ⟨0,r.refl _ j,rfl⟩⟩

#print axioms inputs
#print axioms fresh
#print axioms dead
end HistoryPadding
end Envelope

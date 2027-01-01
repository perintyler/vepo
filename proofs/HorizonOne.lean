import HorizonZero
namespace Envelope
namespace HistoryHorizon
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry
variable {on detour : Bool}

open HistoryBoth

theorem recover (l' : width w≤d) (h : Bound I H B) (g : Bound I G B) (r : Limited d 1 I H G w)
    (j : Face w v) (m : Mixed v) : Winners I H G v := by
  intro F o i
  have s := subset j
  have p := picked m
  let E := HistoryLine.line w v B (owner v) F
  have l : Legal I E :=
    HistoryLine.legal s (fun _ b => h.visible _ (o _ b)) (List.Subset.refl _) o p
  have e := r E l (HistoryLine.sep h) (HistoryLine.sep g) (fun _ _ => Nat.le_refl _)
    ⟨w.eraseDups.map (tip B 0),by simpa [width] using l',
      by rintro _ ⟨x,t,rfl⟩;exact List.mem_map_of_mem (List.mem_eraseDups.mpr t)⟩
    (tip B 0) (HistoryShape.distinct _ _ _) (by
      intro z t
      obtain ⟨x,b,rfl⟩ := List.mem_map.mp t
      exact .inr ⟨x,b,rfl⟩)
  rw [← HistoryLine.winner (a:=owner v) h s o m,← HistoryLine.winner (a:=owner v) g s o m]
  rcases j with rfl|⟨f,b⟩
  · exact e.2.1 _
  have t := e.2.2 i
  unfold E at t
  rwa [HistoryLine.trim h s o p b,HistoryLine.trim g s o p b] at t


theorem diagonalReach (l' : width w≤d) (h : Bound I H B) (g : Bound I G B) (m : Mixed w)
    (s : Limited d 1 I H G w) : Leaves.ReachEq I H G := by
  obtain ⟨x,u,y,v,z⟩ := m
  intro a b p q
  have t := (s (fan w B a) (fanLegal p) (fanSep h) (fanSep g) (fun _ _ => by simp [fan])
    ⟨w.eraseDups.map (B+·),by simpa [width] using l',
      by rintro _ ⟨i,t,rfl⟩;exact List.mem_map_of_mem (List.mem_eraseDups.mpr t)⟩
    (mark B y b) ?_ ?_).1
  · have r := marked h p q u v z
    rw [t,marked g p q u v z] at r
    exact ⟨fun t => Classical.byContradiction fun b => r.mp b t,
      fun t => Classical.byContradiction fun b => r.mpr b t⟩
  · have := h.visible b q
    intro i _ j _ e
    unfold mark at e
    split at e <;> split at e <;> omega
  intro i hi
  obtain ⟨j,jw,rfl⟩ := List.mem_map.mp hi
  unfold mark
  split
  · exact .inl q
  exact .inr ⟨j,jw,rfl⟩


theorem pairOne (h : Bound I H B) (g : Bound I G B) (l : width w≤d) :
    Limited d 1 I H G w ↔ AtMost 1 I H G w := by
  refine ⟨fun p => ?_,restrict⟩
  by_cases a : Mixed w
  · exact HistoryBoth.sound a ⟨diagonalReach l h g a p,fun _ => recover l h g p⟩
  apply (HistoryBoth.alone h g a).mpr
  intro x t
  exact (original h g p (fun _ => x)
    (fun i u j v _ => Classical.byContradiction fun z => a ⟨i,u,j,v,z⟩)
    (by simp [Over,t])).2.1

#print axioms recover
#print axioms diagonalReach
#print axioms pairOne
end HistoryHorizon
end Envelope

import PairProbePrice
namespace Envelope
namespace HistoryPairProbe
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine
variable {F f D : Nat → Nat} {C : Nat} {U : Extension}

theorem compare (h : Bound I H B) (g : Bound I G B) (u : UnitRows I H) (v : UnitRows I G)
    (a : Limited d 2 I H G [0,1]) (p : I x) (q : I y) (z : c≠x)
    (b : Best H [x,y] c n) (f : Best G [x,y] c t) (l : k<d) :
    Before n c k x ↔ Before t c k x := by
  let w := List.range' (B+1) k
  have r : w.Nodup := List.nodup_range' ..
  have o : ∀ i∈w, B+1≤i := HistoryOldPadding.late
  have j := h.visible x p
  have e : B∉w := fun m => by have := o _ m;omega
  have m : x∉w := fun m => by have := o _ m;omega
  have t' : Leaves.Late B (test B x y w) := by
    rintro i (rfl|s)
    · omega
    have := o _ s;omega
  have s := Leaves.sep h t'
  have s' := Leaves.sep g t'
  let F := fun i : Nat => if i=0 then x else B
  have name : Named [0,1] F := by
    simp [Named,F,show x≠B by omega,show B≠x by omega]
  have map : [0,1].map F=[x,B] := by simp [F]
  have y' := a _ (HistoryPairProbe.legal r e m p q) s s' HistoryPairProbe.narrow
    ⟨B::w,by simp [w];omega,fun i b => List.mem_cons.mpr b⟩ F name (by
      rw [map]
      intro i y
      rcases List.mem_cons.mp y with rfl|j
      · exact .inl p
      exact .inr (.inl (List.mem_singleton.mp j)))
  rw [map] at y'
  have x' := (price s p q u r e z b).symm.trans ((y'.2.1 c).trans (price s' p q v r e z f))
  simpa [w] using x'

#print axioms compare
end HistoryPairProbe
end Envelope

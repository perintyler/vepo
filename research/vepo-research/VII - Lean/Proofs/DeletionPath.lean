import DeletionGraph
namespace Envelope
namespace HistoryDeletion
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry
variable {on detour : Bool}

theorem stop (t : Route (chain detour on) 1 c n) : c=1 ∧ n=0 := by
  cases t with
  | self => exact ⟨rfl,rfl⟩
  | step e _ => simp [chain] at e

theorem length (t : Route (chain detour on) 0 1 n) :
    (on=true ∧ n=3) ∨ (detour=true ∧ n=4) := by
  cases t with
  | @step _ x _ _ e r =>
    obtain rfl : x=2 := by simpa [chain] using e
    cases r with
    | @step _ y _ _ e r =>
      have h : (detour=true ∧ y=4) ∨ (on=true ∧ y=3) := by simpa [chain] using e
      rcases h with ⟨u,rfl⟩|⟨u,rfl⟩
      · cases r with
        | @step _ z _ _ e r =>
          obtain rfl : z=3 := by simp [chain,u] at e;exact e
          cases r with
          | @step _ i _ _ e r =>
            obtain rfl : i=1 := by simpa [chain] using e
            exact .inr ⟨u,by rw [(stop r).2]⟩
      cases r with
      | @step _ i _ _ e r =>
        obtain rfl : i=1 := by simpa [chain] using e
        exact .inl ⟨u,by rw [(stop r).2]⟩

theorem short (detour : Bool) : path detour true 0 1 3 :=
  ⟨by simp [Visible],.step (y:=2) (by simp [chain]) (.step (y:=3) (by simp [chain])
    (.step (by simp [chain]) (.self 1)))⟩

theorem long (on : Bool) : path true on 0 1 4 :=
  ⟨by simp [Visible],.step (y:=2) (by simp [chain]) (.step (y:=4) (by simp [chain])
    (.step (y:=3) (by simp [chain]) (.step (by simp [chain]) (.self 1))))⟩

theorem isolated (m : Mixed w) : ¬AtMost n Visible (path false true) (path false false) w := by
  intro q
  have h := HistoryZero.reach (cut (box false true)) (cut (box false false)) m
    (HistoryJoin.raise (Nat.zero_le n) q)
  obtain ⟨_,_,r⟩ := (h 0 1 (by simp [Visible]) (by simp [Visible]) (by decide)).mp ⟨_,short false⟩
  have := length r
  simp at this

#print axioms stop
#print axioms length
#print axioms short
#print axioms long
#print axioms isolated
end HistoryDeletion
end Envelope

import DeletionPath
namespace Envelope
namespace HistoryDeletion
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry
variable {on detour : Bool}

theorem visible (on : Bool) (u : Visible i) (v : Visible j) :
    Reach (path true on) i j ↔ i=j ∨ j=1 := by
  constructor
  · rintro ⟨_,_,r⟩
    by_cases e : i=1
    · subst i
      exact .inr (stop r).1
    unfold Visible at u v
    omega
  rintro (rfl|rfl)
  · exact ⟨0,u,.self _⟩
  by_cases e : i=0
  · subst i;exact ⟨_,long on⟩
  have : i=1 := by unfold Visible at u;omega
  exact ⟨0,u,by rw [this];exact .self _⟩

theorem fixed (on : Bool) (o : Over Visible w) (m : Mixed w) :
    Picks (path true on) w c ↔ c=1 := by
  obtain ⟨x,p,y,q,z⟩ := m
  have b : 1∈w := by
    have u := o x p
    have v := o y q
    have : x=1 ∨ y=1 := by unfold Visible at u v;omega
    rcases this with rfl|rfl <;> assumption
  have u : ∀ i, Copies.Common (path true on) w i → i=1 := by
    intro i h
    obtain ⟨_,_,r⟩ := h _ b
    exact (stop r).1
  rw [Copies.pick (HistoryShape.two ⟨x,p,y,q,z⟩)]
  refine ⟨fun t => u _ t.1,?_⟩
  rintro rfl
  refine ⟨fun i t => (visible on (o i t) (by simp [Visible])).mpr (.inr rfl),?_⟩
  intro i h
  obtain rfl := u i h
  exact .inr ⟨rfl,Nat.le_refl _⟩

theorem unary (w : Word) : AtMost 1 Visible (path true true) (path true false) w := by
  by_cases m : Mixed w
  · apply HistoryBoth.sound m
    constructor
    · intro i j u v
      rw [visible true u v,visible false u v]
    intro v _ r f o i
    by_cases t : Mixed (v.map f)
    · rw [fixed true o t,fixed false o t]
    exact and_congr_right fun l => exists_congr
      (HistoryInterface.constant (Rewire.units ..) (Rewire.units ..) o
        (Nat.lt_of_lt_of_le (by decide) l) t i)
  exact (HistoryBoth.alone (cut (box true true)) (cut (box true false)) m).mpr
    (HistoryCover.units (Rewire.units ..) (Rewire.units ..))

#print axioms visible
#print axioms fixed
#print axioms unary
end HistoryDeletion
end Envelope

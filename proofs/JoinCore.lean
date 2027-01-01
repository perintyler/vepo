import BothGap
namespace Envelope
namespace HistoryJoin
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule

open Leaves
variable {U : Extension}

open Classical in
noncomputable def combine (E U : Extension) : Extension where
  fresh i := E.fresh i ∨ U.fresh i
  parents i := if E.fresh i then E.parents i else U.parents i

theorem left (p : E.fresh i) : (combine E U).parents i=E.parents i := by
  simp [combine,p]

theorem right (s : Separate (Vis I E) (Path E H) U) (p : U.fresh i) :
    (combine E U).parents i=U.parents i := by
  have t : ¬E.fresh i := fun b => s.1 _ (.inr b) p
  simp [combine,t]

theorem narrow (s : Separate (Vis I E) (Path E H) U)
    (a : Prune.Narrow E k) (b : Prune.Narrow U k) : Prune.Narrow (combine E U) k := by
  rintro i (p|p)
  · rw [left p];exact a _ p
  rw [right s p];exact b _ p

theorem sep (r : Separate I H E) (s : Separate (Vis I E) (Path E H) U) :
    Separate I H (combine E U) := by
  refine ⟨fun i p t => t.elim (r.1 i p) (s.1 i (.inl p)),?_⟩
  intro i j n t
  exact ⟨(r.2 _ _ _ t).1,fun p => p.elim (r.2 _ _ _ t).2 (s.2 _ _ _ (.old t)).2⟩

theorem legal (a : Legal I E) (b : Legal (Vis I E) U)
    (s : Separate (Vis I E) (Path E H) U) : Legal I (combine E U) := by
  classical
  obtain ⟨⟨j,g⟩,f,t⟩ := a
  obtain ⟨⟨k,h⟩,r,l⟩ := b
  obtain ⟨m,d⟩ := Leaves.ceiling f j
  have v : ∀ x, U.fresh x → ¬E.fresh x := fun _ p q => s.1 _ (.inr q) p
  refine ⟨⟨j+k,fun i z => ?_⟩,fun i => if E.fresh i then f i else m+r i,?_⟩
  · rcases z with p|p
    · have := g _ p;omega
    have := h _ p;omega
  rintro i (p|p) x y
  · rw [left p] at y
    rcases t _ p _ y with q|⟨q,o⟩
    · exact .inl q
    exact .inr ⟨.inl q,by simpa [p,q] using o⟩
  rw [right s p] at y
  rcases l _ p _ y with (q|q)|⟨q,o⟩
  · exact .inl q
  · exact .inr ⟨.inl q,by simp only [ite_eq_left q,ite_eq_right (v i p)];have := d _ (g _ q);omega⟩
  exact .inr ⟨.inr q,by simp [v _ p,v _ q,o]⟩

#print axioms left
#print axioms right
#print axioms narrow
#print axioms sep
#print axioms legal
end HistoryJoin
end Envelope

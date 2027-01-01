import BridgeCut
namespace Envelope
namespace HistoryBridge
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry
variable {on : Bool}

theorem front (w : Word) (a b : Nat) : table w a b true=link w a b true := by
  funext x y n
  simp [table]

theorem forget (h : Sum (table w a b false) v i n) : Sum (link w a b true) v i n := by
  induction v generalizing n with
  | nil => exact h
  | cons x v ih =>
    obtain ⟨_,_,r,t,rfl⟩ := h
    exact ⟨_,_,r.1,ih t,rfl⟩

theorem retain (q : Sum (link w a b true) v c n) (t : c≠center w) :
    Sum (table w a b false) v c n := by
  induction v generalizing n with
  | nil => exact q
  | cons x v ih =>
    obtain ⟨_,_,r,u,rfl⟩ := q
    exact ⟨_,_,⟨r,.inr (.inr t)⟩,ih u,rfl⟩

theorem scores (p : Mark w a b) (s : v⊆w) (z : ¬Ratio v w) :
    Exact (table w a b true) (table w a b false) v := by
  rw [front]
  have h : ∀ i m, Best (link w a b true) v i m → Best (table w a b false) v i m := by
    intro i m q
    have e : i≠center w := by intro y;subst i;exact z (HistoryDirect.forced p s q)
    exact ⟨retain q.1 e,fun _ _ u => q.2 _ _ (forget u)⟩
  intro i m
  refine ⟨h i m,fun r => ?_⟩
  obtain ⟨j,n,t⟩ := attain (forget r.1)
  obtain ⟨rfl,rfl⟩ := unique r (h j n t)
  exact t

theorem picks (p : Mark w a b) (s : v⊆w) (on : Bool) :
    Picks (history w a b on) v i ↔ Picks (table w a b on) v i := by
  apply and_congr_right
  intro l
  exact exists_congr fun n => (pure p on v (fun _ t => s t) l i n).symm

theorem changed (p : Mark w a b) :
    Picks (history w a b true) w (center w) ∧ ¬Picks (history w a b false) w (center w) := by
  rw [picks p (List.Subset.refl _),picks p (List.Subset.refl _),front]
  refine ⟨(HistoryDirect.change p).1,?_⟩
  rintro ⟨_,_,h⟩
  obtain ⟨_,q⟩ := Copies.common h.1 _ p.2.1
  simp [table] at q

#print axioms front
#print axioms forget
#print axioms retain
#print axioms scores
#print axioms picks
#print axioms changed
end HistoryBridge
end Envelope

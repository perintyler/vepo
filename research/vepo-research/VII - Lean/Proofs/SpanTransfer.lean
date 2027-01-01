import SpanCost
namespace Envelope
namespace HistorySpan
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases
variable {F f D : Nat → Nat} {C : Nat} {U : Extension}

def Capped (C d k m n : Nat) (Q P : Policy) :=
  ∀ (I : Nat → Prop) H G B, Fits k I → Bound I H B → Bound I G B →
    UnitRows I H → UnitRows I G → Ceiling C I H → Ceiling C I G →
    (∀ w, Q w → Limited d m I H G w) → ∀ w, P w → AtMost n I H G w

theorem sufficient (p : Tests k m n Q P) (l : ∀ w, Q w → size C (width w)≤d) :
    Capped C d k m n Q P :=
  fun I H G B i h g u v x y r => p I H G B i h g u v fun w q =>
    (fixed h g x y (l w q)).mp (r _ q)

theorem ordinary (t : ∀ C, ∃ d, Capped C d k m n Q P) : Tests k m n Q P := by
  intro I H G B i h g u v r
  obtain ⟨a,p⟩ := existsBound h
  obtain ⟨b,q⟩ := existsBound g
  obtain ⟨d,s⟩ := t (max a b)
  exact s I H G B i h g u v (widen (Nat.le_max_left ..) p) (widen (Nat.le_max_right ..) q)
    fun _ m => HistoryHorizon.restrict (r _ m)

theorem finite :
    Tests k m n (listed T) P ↔
    ∀ C, Capped C (size C (HistoryHorizon.budget T)) k m n (listed T) P := by
  refine ⟨fun p C => HistorySpan.sufficient p ?_,fun t => HistorySpan.ordinary fun C => ⟨_,t C⟩⟩
  intro w a
  have := HistoryHorizon.covers a
  unfold size
  omega

theorem tightOrder (l : 2≤k) (b : 2≤n) (p : Active P) (t : Capped C d k m n Q P) :
    C≤d+1 := by
  apply Classical.byContradiction
  intro z
  obtain ⟨w,a,r⟩ := p
  let x := d+1
  have f : d<x := by unfold x;omega
  have e : x+1≤C := by unfold x;omega
  have c : ∀ i, i≤C → Ceiling C Visible (HistoryDeep.fork i x) := by
    rintro i h y j _ ⟨v,u⟩
    apply Nat.le_trans ((Copies.shortest ⟨v,u⟩).2 v u)
    rcases u.2 with ⟨_,rfl⟩|⟨_,rfl⟩
    · omega
    split <;> omega
  have y := t _ _ _ _ (fit l) (HistoryDeep.bound x x) (HistoryDeep.bound (x+1) x)
    (HistoryDeep.unit (by omega) (by omega)) (HistoryDeep.unit (by omega) (by omega))
    (c _ (by omega)) (c _ e) (fun _ _ => HistoryDeep.hidden f f (by omega) f) w a
  exact HistoryDeep.changed (by omega : x+x≠x+1+x) r b y

#print axioms sufficient
#print axioms ordinary
#print axioms finite
#print axioms tightOrder
end HistorySpan
end Envelope

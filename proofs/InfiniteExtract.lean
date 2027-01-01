import InfiniteFull
namespace Envelope
namespace HistoryInfinite
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBudgetGraph
variable {on detour : Bool}

theorem chooseList (p : ∀ v∈S, ∃ w, Q w ∧ Matches w v) :
    ∃ T, Part T Q ∧ T.length≤S.length ∧ ∀ v∈S, ∃ w∈T, Matches w v := by
  induction S with
  | nil => exact ⟨[],by simp [Part],by simp,by simp⟩
  | cons x S ih =>
    obtain ⟨w,t,m⟩ := p x (by simp)
    obtain ⟨T,a,b,c⟩ := ih fun v h => p _ (List.mem_cons_of_mem _ h)
    refine ⟨w::T,?_,by simpa using b,?_⟩
    · intro v l
      rcases List.mem_cons.mp l with rfl|l
      · exact t
      exact a _ l
    intro v l
    rcases List.mem_cons.mp l with rfl|l
    · exact ⟨w,by simp,m⟩
    obtain ⟨u,h,j⟩ := c _ l
    exact ⟨u,List.mem_cons_of_mem _ h,j⟩

theorem extract (a : 1≤m) (h : HistoryJoin.Tests k m 1 Q (listed S)) :
    ∃ T, Part T Q ∧ T.length≤HistorySolver.price k S ∧
      Transfer (budget T) k m 1 (listed T) (listed S) := by
  rw [HistoryJoin.law a (Nat.le_refl _),ite_eq_right (by omega),HistoryInterface.exactLaw] at h
  have b := HistorySolver.listLaw k S
  obtain ⟨T,p,l,r⟩ := chooseList (S:=tests k S) (Q:=Q) (fun _ t => h _ (b.1 _ t))
  refine ⟨T,p,l,(HistoryHorizon.finite (Nat.le_refl 1)).mpr ?_⟩
  rw [HistoryJoin.law a (Nat.le_refl _),ite_eq_right (by omega),HistoryInterface.exactLaw,
    ← capTarget]
  exact compose (unitLaw.mpr (rawLaw.mpr fun _ t _ => r _ t)) b.2.same.1

theorem finiteTarget (a : 1≤m) :
    (∃ d, Transfer d k m 1 Q (listed S)) ↔ HistoryJoin.Tests k m 1 Q (listed S) := by
  refine ⟨fun ⟨_,t⟩ => HistoryHorizon.ordinary t,fun t => ?_⟩
  obtain ⟨T,p,_,r⟩ := HistoryInfinite.extract a t
  exact ⟨budget T,fun I H G B j h g x y q => r I H G B j h g x y (fun _ b => q _ (p _ b))⟩

#print axioms chooseList
#print axioms extract
#print axioms finiteTarget
end HistoryInfinite
end Envelope

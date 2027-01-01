import MutualCheck
namespace Envelope
namespace HistoryAliases
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual
variable {F f : Nat → Nat}

theorem count (w : Word) (f : Nat → Bool) :
    (w.filter f).length+(w.filter (fun i => !(f i))).length=w.length := by
  induction w with
  | nil => rfl
  | cons i w ih =>
    cases h : f i <;> simp [h] <;> omega

theorem roots (p : w⊆u.map F) (l : width u≤d+width w) :
    ∃ v : Word, v⊆u ∧ v.length≤d ∧
      (∀ i∈u, i∉v → ∀ j∈u, j∉v → F i=F j → i=j) ∧
      ∀ y∈w, ∃ i∈u, i∉v ∧ F i=y := by
  have e : ∀ y, ∃ i, y∈w → i∈u ∧ F i=y := by
    intro y
    by_cases h : y∈w
    · obtain ⟨i,a,b⟩ := List.mem_map.mp (p h)
      exact ⟨i,fun _ => ⟨a,b⟩⟩
    exact ⟨0,fun b => (h b).elim⟩
  let r := fun y => Classical.choose (e y)
  let f := fun i => decide (r (F i)=i)
  let v := u.eraseDups.filter fun i => !(f i)
  have j : ∀ i∈u, i∉v → r (F i)=i := by
    intro i a b
    simpa [v,List.mem_filter,a,f] using b
  have h : ∀ y∈w, ∃ i∈u, i∉v ∧ F i=y := by
    intro y b
    have g : r y∈u ∧ F (r y)=y := Classical.choose_spec (e y) b
    exact ⟨_,g.1,by simp [v,f,g.2],g.2⟩
  refine ⟨v,fun _ t => List.mem_eraseDups.mp (List.mem_filter.mp t).1,?_,?_,h⟩
  · have z : w.eraseDups⊆(u.eraseDups.filter f).map F := by
      intro y t
      obtain ⟨i,a,b,g⟩ := h y (List.mem_eraseDups.mp t)
      exact List.mem_map.mpr ⟨i,by simp [f,a,j i a b],g⟩
    have a := (Arms.distinct _).length_le_of_subset z
    rw [List.length_map] at a
    have b := count u.eraseDups f
    unfold v
    unfold width at l
    omega
  intro i a b x t s z
  exact (j i a b).symm.trans ((congrArg r z).trans (j x t s))

#print axioms count
#print axioms roots
end HistoryAliases
end Envelope

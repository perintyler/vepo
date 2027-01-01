import AtomTwo
namespace Envelope
namespace HistoryAtom
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q : Word → Prop} {F f D : Nat → Nat} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover

theorem insufficient : ¬Dominates UnitRows pair (One both) := by
  rw [unitLaw,target mixedBoth]
  rintro ⟨w,t,r,z,m,f,p⟩
  have s : both⊆w.map f := (onto m p).trans (by
    intro x u
    obtain ⟨i,a,rfl⟩ := List.mem_map.mp u
    exact List.mem_map_of_mem (subset z a))
  have a := s (show 0∈both by decide)
  have b := s (show 1∈both by decide)
  have c := s (show 2∈both by decide)
  rcases t with rfl|rfl <;> simp [left,right] at a b c <;> omega

def Restricted (Q P : Word → Prop) :=
  ∀ w, pair w → Pass Q w 0 → Pass P w 0

theorem pairTest (t : pair w) : Mixed w ∧ 0∈w := by
  rcases t with rfl|rfl
  · exact ⟨mixedLeft,by decide⟩
  exact ⟨mixedRight,by decide⟩

theorem restrictLaw : Restricted Q (One both) ↔
    (∃ u, Q u ∧ Matches u left) ∧ (∃ u, Q u ∧ Matches u right) := by
  have e (w : Word) (t : pair w) : ¬Pass (One both) w 0 := by
    obtain ⟨m,p⟩ := pairTest t
    intro b
    apply (emitted m p).mp b
    exact ⟨both,rfl,by rcases t with rfl|rfl;exact together.1;exact together.2⟩
  constructor
  · intro a
    have r (w : Word) (t : pair w) : ∃ u, Q u ∧ Matches u w := by
      obtain ⟨m,p⟩ := pairTest t
      exact Classical.byContradiction fun z => e w t (a w t ((emitted m p).mpr z))
    exact ⟨r left (.inl rfl),r right (.inr rfl)⟩
  intro a w t b
  obtain ⟨m,p⟩ := pairTest t
  apply False.elim
  apply (emitted m p).mp b
  rcases t with rfl|rfl
  · exact a.1
  exact a.2

theorem cooperation : Restricted pair (One both) ∧
    (∀ w, pair w → ¬Restricted (One w) (One both)) ∧ ¬Dominates UnitRows pair (One both) := by
  refine ⟨restrictLaw.mpr ⟨⟨left,.inl rfl,reflexive mixedLeft⟩,
    ⟨right,.inr rfl,reflexive mixedRight⟩⟩,?_,insufficient⟩
  intro w p b
  obtain ⟨⟨x,t,r⟩,⟨y,u,s⟩⟩ := restrictLaw.mp b
  unfold One at t u
  subst x y
  rcases p with rfl|rfl
  · exact separate.1 s
  exact separate.2 r

#print axioms insufficient
#print axioms restrictLaw
#print axioms cooperation
end HistoryAtom
end Envelope

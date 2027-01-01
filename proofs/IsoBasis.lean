import IsoPeak
namespace Envelope
namespace HistoryIso
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth

theorem equalLength (b : Basis P S) (h : Equivalent (listed T) P)
    (e : T.length=S.length) : Basis P T := by
  refine ⟨h,?_⟩
  intro w t p
  have r := HistoryBasis.minimum b (T:=T.erase w)
    ⟨p,compose h.2 (includeAll fun _ x => List.mem_of_mem_erase x)⟩
  rw [List.length_erase_of_mem t] at r
  have := List.length_pos_of_mem t
  omega

theorem replace (b : Basis P S) (t : Peak P v) (p : u∈S) (r : Profile u v) :
    Basis P (v::S.erase u) := by
  have h := (congruent (necessary b u p).1 t.1).mpr r
  apply equalLength b
  · constructor
    · apply compose _ b.same.1
      apply localLaw.mpr
      intro w a
      by_cases e : w=u
      · subst w
        exact compose (includeAll (by simp [HistoryAtom.One,listed])) h.2
      exact includeAll (by simp [HistoryAtom.One,listed,(List.mem_erase_of_ne e).mpr a])
    apply localLaw.mpr
    intro w a
    rcases List.mem_cons.mp a with rfl|q
    · exact t.2.1
    exact implied b (List.mem_of_mem_erase q)
  rw [List.length_cons,List.length_erase_of_mem p]
  have := List.length_pos_of_mem p
  omega

theorem occurs (b : Basis P S) : (∃ T, Basis P T ∧ v∈T) ↔ Peak P v := by
  refine ⟨fun ⟨_,c,p⟩ => maximal c p,?_⟩
  intro t
  obtain ⟨_,p,h⟩ := represents b t
  exact ⟨_,replace b t p h,by simp⟩

theorem uniqueAt (b : Basis P S) (t : Peak P v) :
    ∃ u, u∈S ∧ Profile u v ∧ ∀ w∈S, Profile w v → w=u := by
  obtain ⟨u,p,h⟩ := represents b t
  refine ⟨u,p,h,?_⟩
  intro w q r
  have g := (bothWays (necessary b u p).1 t.1).mpr h
  exact apart b q p (trans (necessary b u p).1 (raw (necessary b w q).1 r) g.2)

#print axioms replace
#print axioms occurs
#print axioms uniqueAt
end HistoryIso
end Envelope

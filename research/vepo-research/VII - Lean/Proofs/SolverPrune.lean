import SolverProject
namespace Envelope
namespace HistorySolver
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistoryAdd

def prune : List Word → List Word
  | [] => []
  | w::S =>
    let T := prune S
    if T.any (fun u => supplies u w) then T
    else w::T.filter (fun v => !supplies w v)

structure Good (S T : List Word) : Prop where
  part : T⊆S
  nodup : T.Nodup
  apart : ∀ u∈T, ∀ v∈T, Matches u v → u=v
  all : ∀ v∈S, ∃ u∈T, Matches u v

theorem pruned (m : Part S Mixed) : Good S (prune S) := by
  induction S with
  | nil => exact ⟨by simp [prune],by simp [prune],by simp [prune],by simp⟩
  | cons x xs ih =>
    have a := m x (by simp)
    have g := ih (fun v h => m v (by simp [h]))
    have b : Part (prune xs) Mixed := fun v h => m v (by simp [g.part h])
    rw [prune]
    dsimp only
    split
    · next h =>
      obtain ⟨v,p,r⟩ := List.any_eq_true.mp h
      refine ⟨fun i l => List.mem_cons_of_mem _ (g.part l),g.nodup,g.apart,?_⟩
      intro w e
      rcases List.mem_cons.mp e with rfl|q
      · exact ⟨_,p,(suppliesLaw a).mp r⟩
      exact g.all _ q
    · next h =>
      let T := (prune xs).filter fun v => !supplies x v
      have no : ∀ v∈prune xs, ¬Matches v x := fun v p r =>
        h (List.any_eq_true.mpr ⟨v,p,(suppliesLaw a).mpr r⟩)
      have sub : T⊆prune xs := List.filter_sublist.subset
      have gone : ∀ v∈T, ¬Matches x v := by
        intro v p r
        have z := (List.mem_filter.mp p).2
        simp [(suppliesLaw (b _ (sub p))).mpr r] at z
      refine ⟨List.cons_subset_cons _ (sub.trans g.part),
        List.nodup_cons.mpr ⟨fun p => gone x p (reflexive a),List.filter_sublist.nodup g.nodup⟩,?_,?_⟩
      · intro u r v s e
        rcases List.mem_cons.mp r with rfl|p <;> rcases List.mem_cons.mp s with rfl|q
        · rfl
        · exact (gone _ q e).elim
        · exact (no _ (sub p) e).elim
        exact g.apart _ (sub p) _ (sub q) e
      intro w e
      rcases List.mem_cons.mp e with rfl|q
      · exact ⟨_,by simp,reflexive a⟩
      obtain ⟨v,r,s⟩ := g.all _ q
      by_cases z : supplies x v=true
      · exact ⟨x,by simp,HistoryIso.trans (m _ (by simp [q])) ((suppliesLaw (b _ r)).mp z) s⟩
      exact ⟨_,List.mem_cons_of_mem _ (List.mem_filter.mpr ⟨r,by simp [z]⟩),s⟩

#print axioms pruned
end HistorySolver
end Envelope

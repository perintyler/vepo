import CountCandidates
namespace Envelope
namespace HistoryCounts
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistoryKCost

def equal (u v : Word) :=
  (scale v.length (counts u)).isPerm (scale u.length (counts v))

theorem equalLaw (a : Mixed u) (b : Mixed v) : equal u v=true ↔ Profile u v :=
  List.isPerm_iff.trans (byCounts a b).symm

def thin : List Word → List Word
  | [] => []
  | w::ws =>
    let s := thin ws
    if s.any (equal w) then s else w::s

structure Pack (S T : List Word) : Prop where
  incl : T⊆S
  unique : T.Nodup
  apart : ∀ u∈T, ∀ v∈T, Profile u v → u=v
  all : ∀ v∈S, ∃ u∈T, Profile u v

theorem packed (m : Part S Mixed) : Pack S (thin S) := by
  induction S with
  | nil => exact ⟨by simp [thin],by simp [thin],by simp [thin],by simp⟩
  | cons x xs ih =>
    have a := m x (by simp)
    have t := ih (fun v h => m v (by simp [h]))
    have b : Part (thin xs) Mixed := fun v h => m v (by simp [t.incl h])
    have self : Profile x x := (bothWays a a).mp ⟨reflexive a,reflexive a⟩
    rw [thin]
    dsimp only
    split
    · next h =>
      obtain ⟨v,p,r⟩ := List.any_eq_true.mp h
      refine ⟨fun i l => List.mem_cons_of_mem _ (t.incl l),t.unique,t.apart,?_⟩
      intro w e
      rcases List.mem_cons.mp e with rfl|q
      · exact ⟨_,p,HistoryIso.reverse a (b _ p) ((equalLaw a (b _ p)).mp r)⟩
      exact t.all _ q
    · next h =>
      have no : ∀ v∈thin xs, ¬Profile x v := fun v p r =>
        h (List.any_eq_true.mpr ⟨v,p,(equalLaw a (b _ p)).mpr r⟩)
      refine ⟨List.cons_subset_cons _ t.incl,List.nodup_cons.mpr ⟨fun p => no x p self,t.unique⟩,?_,?_⟩
      · intro u r v s e
        rcases List.mem_cons.mp r with rfl|p <;> rcases List.mem_cons.mp s with rfl|q
        · rfl
        · exact (no _ q e).elim
        · exact (no _ p (HistoryIso.reverse (b _ p) a e)).elim
        exact t.apart _ p _ q e
      intro w e
      rcases List.mem_cons.mp e with rfl|q
      · exact ⟨_,by simp,self⟩
      obtain ⟨v,r,s⟩ := t.all _ q
      exact ⟨_,List.mem_cons_of_mem _ r,s⟩

#print axioms equalLaw
#print axioms packed
end HistoryCounts
end Envelope

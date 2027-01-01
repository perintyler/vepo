import OldPadMembers
namespace Envelope
namespace HistoryOldPadding
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistoryMany HistoryLine
variable {F f : Nat → Nat} {A C D : Word}

theorem included (m : x∈maxima H w) : x∈w :=
  List.mem_eraseDups.mp (List.mem_filter.mp m).1

theorem distinct (H : Row) (w : Word) : (maxima H w).Nodup :=
  List.filter_sublist.nodup (Arms.distinct _)

theorem survivors (h : Bound I H B) (r : UnitRows I H) (s : Separate I H E)
    (l : Linked E b A) (n : A.Nodup) (f : ∀ j∈A, B≤j) (o : Over I w)
    (q : maxima H w=b::v) :
    (maxima (Path E H) (A++w)).Perm (A.headD b::v) := by
  cases A with
  | nil =>
    simp only [List.nil_append,List.headD_nil,oldMax s o,q]
    exact List.Perm.refl _
  | cons i A =>
    have p : b∈w := included (H:=H) (by rw [q];simp)
    have t : v⊆w := fun _ a => included (H:=H) (by rw [q];exact List.mem_cons_of_mem _ a)
    have y := HistoryOldPadding.distinct H w
    rw [q,List.nodup_cons] at y
    have a : i∉v := fun j => Nat.not_le_of_gt (h.visible _ (o _ (t j))) (f i (by simp))
    apply (List.perm_ext_iff_of_nodup (HistoryOldPadding.distinct ..)
      (List.nodup_cons.mpr ⟨a,y.2⟩)).mpr
    intro x
    rw [List.mem_cons]
    constructor
    · intro m
      by_cases z : x=i
      · exact .inl z
      have e := (maximalOld h r s p l f o (HistoryOldPadding.below l z m)).mp m
      rw [q] at e
      exact .inr ((List.mem_cons.mp e.1).resolve_left e.2)
    rintro (rfl|m)
    · exact top h s (o _ p) l n f o
    apply (maximalOld h r s p l f o (t m)).mpr
    rw [q]
    exact ⟨List.mem_cons_of_mem _ m,fun e => y.1 (e ▸ m)⟩

#print axioms included
#print axioms distinct
#print axioms survivors
end HistoryOldPadding
end Envelope

import PaddingPlace
namespace Envelope
namespace HistoryPadding
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases
variable {F f : Nat → Nat} {A C D : Word}

def label (A : Word) (B : Nat) (f : Nat → Nat) (i : Nat) :=
  if i∈A then tip B 0 i else f i

theorem disjoint (e : u.eraseDups=A++C) (p : x∈C) : x∉A := by
  have h := Arms.distinct u
  rw [e] at h
  exact fun t => (List.nodup_append.mp h).2.2 _ t _ p rfl

theorem applyNames (e : u.eraseDups=A++C) :
    u.eraseDups.map (label A B f) = A.map (tip B 0) ++ C.map f := by
  rw [e,List.map_append]
  have a : A.map (label A B f)=A.map (tip B 0) :=
    List.map_congr_left (fun _ p => by simp [label,p])
  have c : C.map (label A B f)=C.map f :=
    List.map_congr_left (fun _ p => by simp [label,disjoint e p])
  rw [a,c]

theorem oldSide (e : u.eraseDups=A++C) (p : x∈u) (z : x∉A) : x∈C :=
  (List.mem_append.mp (e ▸ List.mem_eraseDups.mpr p : x∈A++C)).resolve_left z

theorem named (h : Bound I H B) (e : u.eraseDups=A++C) (n : Named C f)
    (o : Over I (C.map f)) : Named u (label A B f) := by
  have b : ∀ i∈u, i∉A → f i<B :=
    fun _ p z => h.visible _ (o _ (List.mem_map_of_mem (oldSide e p z)))
  intro i p j q a
  have t := b i p
  have s := b j q
  unfold label tip at a
  split at a <;> split at a
  · omega
  · have := s (by assumption)
    omega
  · have := t (by assumption)
    omega
  exact n _ (oldSide e p (by assumption)) _ (oldSide e q (by assumption)) a

theorem visible (e : u.eraseDups=A++C) (o : Over I (C.map f)) :
    Over (Leaves.Vis I (HistoryLine.line A v B a F)) (u.map (label A B f)) := by
  intro x t
  obtain ⟨i,p,rfl⟩ := List.mem_map.mp t
  unfold label
  split
  · exact .inr ⟨i,by assumption,rfl⟩
  exact .inl (o _ (List.mem_map_of_mem (oldSide e p (by assumption))))

#print axioms disjoint
#print axioms applyNames
#print axioms oldSide
#print axioms named
#print axioms visible
end HistoryPadding
end Envelope

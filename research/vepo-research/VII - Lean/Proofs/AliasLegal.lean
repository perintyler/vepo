import AliasRoots
namespace Envelope
namespace HistoryAliases
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual
variable {F f : Nat → Nat}

def buds (v : Word) (B : Nat) (F : Nat → Nat) : Extension where
  fresh z := ∃ i∈v, z=B+i
  parents z := [F (z-B)]

def rename (v : Word) (B : Nat) (F : Nat → Nat) (i : Nat) :=
  if i∈v then B+i else F i

theorem legal (s : v⊆u) (o : Over I (u.map F)) : Legal I (buds v B F) := by
  constructor
  · refine ⟨B+v.sum+1,?_⟩
    rintro _ ⟨i,t,rfl⟩
    have := HistoryShape.limit t
    omega
  refine ⟨id,?_⟩
  rintro _ ⟨i,t,rfl⟩ y b
  simp [buds] at b
  subst y
  exact .inl (o _ (List.mem_map_of_mem (s t)))

theorem sep (h : Bound I H B) : Separate I H (buds v B F) :=
  Leaves.sep h (by rintro _ ⟨i,_,rfl⟩;omega)

theorem room (l : v.length≤d) : Fits d (buds v B F).fresh :=
  ⟨v.map (B+·),by simpa using l,by rintro _ ⟨i,t,rfl⟩; exact List.mem_map_of_mem t⟩

theorem named (h : Bound I H B) (o : Over I (u.map F))
    (j : ∀ i∈u, i∉v → ∀ x∈u, x∉v → F i=F x → i=x) :
    Named u (rename v B F) := by
  intro i p x q e
  have a := h.visible _ (o _ (List.mem_map_of_mem p))
  have b := h.visible _ (o _ (List.mem_map_of_mem q))
  unfold rename at e
  split at e <;> split at e <;> try omega
  exact j _ p (by assumption) _ q (by assumption) e

theorem visible (o : Over I (u.map F)) :
    Over (Leaves.Vis I (buds v B F)) (u.map (rename v B F)) := by
  intro x t
  obtain ⟨i,a,rfl⟩ := List.mem_map.mp t
  unfold rename
  split
  · exact .inr ⟨i,by assumption,rfl⟩
  exact .inl (o _ (List.mem_map_of_mem a))

#print axioms legal
#print axioms sep
#print axioms room
#print axioms named
#print axioms visible
end HistoryAliases
end Envelope

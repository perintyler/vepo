import ZeroOld
namespace Envelope
namespace HistoryZero
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin

theorem sufficient (a : Off I H G) (b : Old I H G w) (m : Mixed w) :
    AtMost 0 I H G w := by
  intro E _ s r d f n o
  by_cases t : ∃ i∈w.map f, E.fresh i
  · obtain ⟨i,p,q⟩ := t
    apply isolated s r d o a _ p q
    obtain ⟨x,l,y,u,z⟩ := m
    exact ⟨f x,List.mem_map_of_mem l,f y,List.mem_map_of_mem u,fun e => z (n x l y u e)⟩
  have u : Over I (w.map f) := fun i p => (o i p).resolve_right fun q => t ⟨i,p,q⟩
  exact (sameOld s r u).mpr (b f n u)

theorem key (h : Bound I H B) (g : Bound I G B) (m : Mixed w) :
    AtMost 0 I H G w ↔ Off I H G ∧ Old I H G w :=
  ⟨fun r => ⟨reach h g m r,old h g r⟩,fun t => sufficient t.1 t.2 m⟩

theorem alone (h : Bound I H B) (g : Bound I G B) (m : ¬Mixed w) :
    AtMost 0 I H G w ↔ Alone I H G w := by
  constructor
  · intro q x p
    exact (old h g q (fun _ => x)
      (fun i u j v _ => Classical.byContradiction fun z => m ⟨i,u,j,v,z⟩)
      (by simp [Over,p])).2.1
  exact fun t E a b c _ => (HistoryShape.alone h g m).mpr t E a b c

theorem widthOf {f : Nat → Nat} (a : Named w f) : width (w.map f)=width w := by
  rw [width,ordered a,List.length_map,width]

theorem wide (h : Bound I H B) (g : Bound I G B) (a : Fits k I)
    (p : k<width w) (m : Mixed w) : AtMost 0 I H G w ↔ Off I H G := by
  rw [key h g m]
  refine ⟨And.left,fun t => ⟨t,?_⟩⟩
  intro f n o
  exact (Nat.not_le_of_lt p (by simpa only [widthOf n] using overCap a o)).elim

#print axioms sufficient
#print axioms key
#print axioms alone
#print axioms widthOf
#print axioms wide
end HistoryZero
end Envelope

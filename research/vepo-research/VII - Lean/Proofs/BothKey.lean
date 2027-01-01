import BothSound
namespace Envelope
namespace HistoryBoth
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule

theorem extract (h : Bound I H B) (g : Bound I G B) (r : SeenOne I H G w)
    (j : Face w v) (m : Mixed v) : Winners I H G v := by
  intro F o i
  have s := subset j
  have p := picked m
  let E := HistoryLine.line w v B (owner v) F
  have l : Legal I E :=
    HistoryLine.legal s (fun _ b => h.visible _ (o _ b)) (List.Subset.refl _) o p
  have e := r E l (HistoryLine.sep h) (HistoryLine.sep g) (fun _ _ => Nat.le_refl _)
    (tip B 0) (HistoryShape.distinct _ _ _) (by
      intro z t
      obtain ⟨x,b,rfl⟩ := List.mem_map.mp t
      exact .inr ⟨x,b,rfl⟩)
  rw [← HistoryLine.winner (a:=owner v) h s o m,← HistoryLine.winner (a:=owner v) g s o m]
  rcases j with rfl|⟨f,b⟩
  · exact e.2.1 _
  have t := e.2.2 i
  unfold E at t
  rwa [HistoryLine.trim h s o p b,HistoryLine.trim g s o p b] at t

theorem key (h : Bound I H B) (g : Bound I G B) (m : Mixed w) :
    SeenOne I H G w ↔ IDKey I H G w :=
  ⟨fun r => ⟨reach h g m r,fun _ => extract h g r⟩,sound m⟩

theorem weaken (t : Seen I H G w) : SeenOne I H G w :=
  fun E l s r _ => t E l s r

theorem alone (h : Bound I H B) (g : Bound I G B) (m : ¬Mixed w) :
    SeenOne I H G w ↔ Alone I H G w := by
  constructor
  · intro r x ix
    have a := Leaves.baseRoom I B
    have u := (r _ a.legal (Leaves.sep h a.late) (Leaves.sep g a.late)
      (fun _ b => False.elim b) (fun _ => x)
      (fun i p j q _ => Classical.byContradiction fun z => m ⟨i,p,j,q,z⟩)
      (by simp [Over,ix])).2.1
    rwa [Prune.noPath,Prune.noPath] at u
  exact fun a => weaken ((HistoryShape.alone h g m).mpr a)

open Classical in
theorem policy (h : Bound I H B) (g : Bound I G B) :
    (∀ w, P w → SeenOne I H G w) ↔
      ∀ w, P w → if Mixed w then IDKey I H G w else Alone I H G w := by
  apply forall_congr'
  intro w
  apply forall_congr'
  intro _
  split
  · exact key h g (by assumption)
  exact alone h g (by assumption)

#print axioms extract
#print axioms key
#print axioms weaken
#print axioms alone
#print axioms policy
end HistoryBoth
end Envelope

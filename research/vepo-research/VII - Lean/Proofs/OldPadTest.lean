import OldPadScore
namespace Envelope
namespace HistoryOldPadding
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistoryMany HistoryLine
variable {F f : Nat → Nat} {A C D : Word}

theorem support (e : (u.map f).eraseDups=A++w.eraseDups) :
    x∈u.map f ↔ x∈A++w := by
  rw [← List.mem_eraseDups,e,List.mem_append,List.mem_eraseDups,List.mem_append]

theorem compare (h : Bound I H B) (g : Bound I G B) (o : Over I w)
    (p : I b) (l : width w≤width u) (t : width u≤d+width w) (a : Limited d 1 I H G u) :
    let A := List.range' B (width u-width w)
    let E := rail A b
    ∀ i, Picks (Path E H) (maxima (Path E H) (A++w)) i ↔
      Picks (Path E G) (maxima (Path E G) (A++w)) i := by
  let A := List.range' B (width u-width w)
  let E := rail A b
  have n : A.Nodup := List.nodup_range' ..
  have z : b∉A := fun q => Nat.not_le_of_gt (h.visible _ p) (late b q)
  have y : Leaves.Late B E := fun _ q => late _ q
  have room : Fits d E.fresh :=
    ⟨A,by unfold A;rw [List.length_range'];omega,fun _ q => q⟩
  obtain ⟨F,j,e⟩ := arrange h o l
  have left : u.map F⊆A++w := fun _ x => (HistoryOldPadding.support e).mp x
  have right : A++w⊆u.map F := fun _ x => (HistoryOldPadding.support e).mpr x
  have vis : Over (Leaves.Vis I E) (u.map F) := by
    intro i q
    rcases List.mem_append.mp (left q) with x|x
    · exact .inr x
    exact .inl (o _ x)
  have b := a E (HistoryOldPadding.legal n p z) (Leaves.sep h y) (Leaves.sep g y)
    (fun _ _ => Nat.le_refl _) room F j vis
  exact fun i => (permPicks (maximal right left)).trans
    ((b.2.2 i).trans (permPicks (maximal left right)))

#print axioms support
#print axioms compare
end HistoryOldPadding
end Envelope

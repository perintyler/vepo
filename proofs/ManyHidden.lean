import ManyCeiling
namespace Envelope
namespace HistoryMany
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases
variable {F f : Nat → Nat} {A C D : Word}

theorem hidden (z : ¬HistoryMutual.Supplies d u w) :
    Free d (members w) (denseRow w true) (denseRow w false) u := by
  intro E _ s r f F a o
  have b := overCap (space (HistoryInterface.capLaw.mpr (Nat.le_refl (width w))) f) o
  rw [widthOf a] at b
  have eq : maxima (Path E (denseRow w true)) (u.map F)=
      maxima (Path E (denseRow w false)) (u.map F) := by
    apply maximaEq o
    intro x y _ p _
    exact ⟨Leaves.pass s (fun _ _ i j _ => total false i j) p,
      Leaves.pass r (fun _ _ i j _ => total true i j) p⟩
  refine ⟨eq,HistoryMany.raw s r (fun h => z ⟨b,.inl h⟩),?_⟩
  let v := maxima (Path E (denseRow w true)) (u.map F)
  by_cases l : d<v.length
  · intro c
    exact iff_of_false (longer s o (fun _ _ => total true) f l)
      (longer r o (fun _ _ => total false) f (by rw [← eq];exact l))
  have k : v.length≤width u := by
    rw [← widthOf a]
    exact List.filter_sublist.length_le
  have miss : ¬HistoryMutual.Raw v w := by
    rintro ⟨p,g,q⟩
    exact z ⟨b,.inr ⟨v.map g,by simpa using p,by rw [List.length_map];omega,q⟩⟩
  rw [← eq]
  simpa only [EqualPicks,v,List.map_id] using HistoryMany.raw (F:=id) s r miss

theorem necessary (t : Unlimited d k 1 Q P) : Condition d k Q P := by
  intro v l
  obtain ⟨a,x,b,y,e⟩ := l.1
  have p : Mark v a b := ⟨x,y,e⟩
  apply Classical.byContradiction
  intro z
  obtain ⟨u,⟨m,w,q,h⟩,f,rfl⟩ := l.2.2
  have r := t _ _ _ _ (HistoryInterface.capLaw.mpr l.2.1) (boxed _ true) (boxed _ false)
    (unitsDense ..) (unitsDense ..) (fun _ j => HistoryMany.hidden (fun i => z ⟨_,j,i⟩)) _ q
  have u := HistoryBoth.extract (boxed _ true) (boxed _ false) r h m f (fun _ b => b)
  exact (HistoryMutual.change p).2 ((u _).mp (HistoryMutual.change p).1)

#print axioms hidden
#print axioms necessary
end HistoryMany
end Envelope

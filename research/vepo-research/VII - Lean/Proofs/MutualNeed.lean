import MutualTop
namespace Envelope
namespace HistoryMutual
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp
variable {on detour : Bool}

theorem hidden (z : ¬Supplies d u w) :
    Limited d 1 (members w) (denseRow w true) (denseRow w false) u := by
  by_cases b : width u≤d+width w
  · intro E _ s r k f F a o
    have eq : maxima (Path E (denseRow w true)) (u.map F)=
        maxima (Path E (denseRow w false)) (u.map F) := by
      apply maximaEq o
      intro x y _ p _
      exact ⟨Leaves.pass s (fun _ _ i j _ => total false i j) p,
        Leaves.pass r (fun _ _ i j _ => total true i j) p⟩
    refine ⟨eq,rawPick k s r (fun h => z ⟨b,.inl h⟩),?_⟩
    rw [← eq]
    apply keepPicks k s r
    intro v p q l t
    exact z ⟨b,.inr ⟨v,by omega,ceiling a f (fun _ _ => total true) o p q l,t⟩⟩
  exact vacant (HistoryInterface.capLaw.mpr (Nat.le_refl _)) (Nat.lt_of_not_ge b)

theorem necessary (t : Transfer d k 1 1 Q P) : Condition d k Q P := by
  intro v l
  obtain ⟨a,x,b,y,e⟩ := l.1
  have p : Mark v a b := ⟨x,y,e⟩
  apply Classical.byContradiction
  intro z
  obtain ⟨u,⟨m,w,q,h⟩,f,rfl⟩ := l.2.2
  have r := t _ _ _ _ (HistoryInterface.capLaw.mpr l.2.1) (boxed _ true) (boxed _ false)
    (unitsDense ..) (unitsDense ..) (fun _ j => hidden (fun i => z ⟨_,j,i⟩)) _ q
  have u := HistoryBoth.extract (boxed _ true) (boxed _ false) r h m f (fun _ b => b)
  exact (HistoryMutual.change p).2 ((u _).mp (HistoryMutual.change p).1)

#print axioms hidden
#print axioms necessary
end HistoryMutual
end Envelope

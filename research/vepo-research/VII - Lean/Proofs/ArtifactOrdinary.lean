import ArtifactBridge
namespace Envelope
namespace HistoryArtifact
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryDeletion
variable {on detour : Bool}

def ordinary (w : Word) : Packet :=
  ⟨w.eraseDups,CoverDAG.emit w (owner w) true,CoverDAG.emit w (owner w) false,
    CoverDAG.ceiling w,CoverDAG.source w (owner w),center w⟩

theorem ordinaryLaw (z : Miss Q P w) (t : P w ∨ 1≤n) :
    Valid m n Q P (ordinary w) := by
  obtain ⟨h,g,x,y,d,_,q,_⟩ := exampleOf z
  dsimp only [Valid,ordinary]
  rw [support]
  refine ⟨Arms.distinct w,h,g,x,y,d,?_⟩
  intro a
  have r : ∀ v, P v → AtMost n (members w) (HistoryReplay.old w true) (HistoryReplay.old w false) v :=
    a (fun u p E e b c _ => q u p E e b c)
  rcases t with t|l
  · have b := HistoryZero.old (oldBound w true) (oldBound w false)
      (HistoryJoin.raise (Nat.zero_le n) (r w t)) id (fun _ _ _ _ e => e) (by simp [Over,members])
    apply HistoryOld.change z.1.1
    simpa using b
  obtain ⟨v,⟨u,j,b,f⟩,F,e⟩ := z.1.2.2
  have c := HistoryBoth.extract (oldBound w true) (oldBound w false)
    (HistoryJoin.raise l (r j b)) f u F (by rw [← e];exact fun _ t => t)
  subst w
  obtain ⟨_,_,a⟩ := (c _).mp ⟨HistoryShape.two z.1.1,_,before z.1.1⟩
  exact after z.1.1 a

theorem rawGap (p : w∈HistoryOld.missing T S) :
    Valid m 0 (listed T) (listed S) (ordinary w) := by
  have h := HistoryOld.missingLaw.mp p
  exact ordinaryLaw (HistoryOld.miss h) (.inl h.1)

theorem imageGap (l : 1≤n) (p : w∈gaps T S) :
    Valid m n (listed T) (listed S) (ordinary w) :=
  ordinaryLaw (gapLaw.mp p).2 (.inr l)

#print axioms ordinaryLaw
#print axioms rawGap
#print axioms imageGap
end HistoryArtifact
end Envelope

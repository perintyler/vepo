import DeletionTests
namespace Envelope
namespace HistoryDeletion
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry
variable {on detour : Bool}

theorem ordinary (t : Cuts k m n Q P) (l : width w≤k) (r : Miss Q P w) :
    ∀ u, P u → AtMost n (members w) (HistoryReplay.old w true) (HistoryReplay.old w false) u := by
  obtain ⟨h,g,x,y,d,_,q,_⟩ := exampleOf r
  exact t _ _ _ _ _ _ (HistoryInterface.capLaw.mpr l) h g x y d
    (fun v p E a b c _ => q v p E a b c)

theorem raw (t : Cuts k m n Q P) : HistoryOld.Check k Q P := by
  refine ⟨needed t,fun w p => Nat.lt_of_not_ge fun l => ?_⟩
  have y := HistoryZero.old (oldBound w true) (oldBound w false)
    (HistoryJoin.raise (Nat.zero_le n) (ordinary t l (HistoryOld.miss p) w p.1))
    id (fun _ _ _ _ e => e) (by simp [Over,members])
  apply HistoryOld.change p.2.1
  simpa using y

theorem images (t : Cuts k m n Q P) (l : 1≤n) : Within k Q P := by
  rw [bySize]
  intro w p
  apply Nat.lt_of_not_ge
  intro r
  have z := ordinary t r p
  obtain ⟨v,⟨u,y,b,d⟩,f,e⟩ := p.1.2.2
  have a := HistoryBoth.extract (oldBound w true) (oldBound w false)
    (HistoryJoin.raise l (z y b)) d u f (by rw [← e];exact fun _ t => t)
  subst w
  obtain ⟨_,_,h⟩ := (a _).mp ⟨HistoryShape.two p.1.1,_,before p.1.1⟩
  exact after p.1.1 h

#print axioms ordinary
#print axioms raw
#print axioms images
end HistoryDeletion
end Envelope

import CycleLift
namespace Envelope
namespace HistoryAcyclic
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth
variable {on detour : Bool}

theorem facePair (p : Face [0,1] v) (m : Mixed v) : v=[0,1] := by
  rcases p with rfl|⟨f,rfl⟩
  · rfl
  rw [show ([0,1] : Word).eraseDups=[0,1] by decide] at m ⊢
  cases a : f 0 <;> cases b : f 1 <;> simp [a,b,Mixed] at m ⊢

theorem pairSound (r : UnitRows I H) (s : UnitRows I G) (e : Off I H G)
    (t : ∀ x y, I x → I y → x≠y → ∀ c, Picks H [x,y] c ↔ Picks G [x,y] c) :
    AtMost 1 I H G [0,1] := by
  apply HistoryBoth.sound (mixedLaw.mp (by decide))
  constructor
  · intro x y p q
    by_cases z : x=y
    · subst y
      exact iff_of_true ⟨0,r.refl _ p⟩ ⟨0,s.refl _ p⟩
    exact e _ _ p q z
  intro v f m
  rw [facePair f m]
  intro F o
  by_cases z : F 0=F 1
  · apply unweighted r s o (by simp)
    simp [Mixed,z]
  exact t _ _ (o (F 0) (by simp)) (o (F 1) (by simp)) z

def Mutual (I : Nat → Prop) (H G : Row) :=
  ∀ x y, I x → I y → x≠y → Reach H x y → Reach H y x →
    ∀ c, Picks H [x,y] c ↔ Picks G [x,y] c

theorem remaining (h : Bound I H B) (g : Bound I G B) (r : UnitRows I H) (s : UnitRows I G)
    (l : 1≤d) (t : Limited d 1 I H G [0,0,1]) :
    AtMost 1 I H G [0,1] ↔ Mutual I H G := by
  have e := HistoryHorizon.detect h g (mixedLaw.mp (by decide))
    (show width [0,0,1]≤d+2 from Nat.le_add_left 2 d) t
  constructor
  · intro a x y p q _ _ _
    have b := HistoryBoth.extract h g a (.inl rfl) (mixedLaw.mp (by decide))
    simpa [name2] using b (name2 x y) (by simp [Over,name2,p,q])
  intro a
  apply pairSound r s e
  intro x y p q z c
  by_cases u : Reach H x y
  · by_cases v : Reach H y x
    · exact a _ _ p q z u v c
    have b := liftOne (c:=c) h g q p v (fun o => v ((e y x q p (Ne.symm z)).mpr o)) l t
    exact (permPicks (List.Perm.swap ..)).trans (b.trans (permPicks (List.Perm.swap ..)))
  exact liftOne h g p q u (fun o => u ((e _ _ p q z).mpr o)) l t

#print axioms facePair
#print axioms pairSound
#print axioms remaining
end HistoryAcyclic
end Envelope

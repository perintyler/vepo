import PairUpper
namespace Envelope
namespace HistoryPairProbe
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine
variable {F f D : Nat → Nat} {C : Nat} {U : Extension}

theorem self (u : UnitRows I H) (p : I x) : Best H [x,x] x 0 := by
  refine ⟨pairSum (u.refl _ p) (u.refl _ p),?_⟩
  intro c n t
  obtain ⟨i,j,h,_,rfl⟩ := HistoryPairCost.split t
  have z := fun e : i=0 => u.zero _ _ (e ▸ h)
  unfold Before
  omega

theorem unary (h : Bound I H B) (g : Bound I G B) (u : UnitRows I H) (v : UnitRows I G)
    (a : Limited d m I H G [0,1]) : AtMost 1 I H G [0,1] := by
  have l : Mixed [0,1] := mixedLaw.mp (by decide)
  apply HistoryBoth.sound l
  constructor
  · intro x y p q
    by_cases z : x=y
    · subst y
      exact iff_of_true ⟨0,u.refl _ p⟩ ⟨0,v.refl _ p⟩
    exact HistoryHorizon.detect h g l (by change 2≤d+2;omega) a _ _ p q z
  intro w j b F o c
  rw [HistoryPairProbe.face j b] at o ⊢
  by_cases z : F 0=F 1
  · have p : I (F 1) := o _ (List.mem_map_of_mem (by simp))
    simp only [List.map_cons,List.map_nil,z]
    constructor
    · rintro ⟨l,n,b⟩
      exact ⟨l,0,(unique b (HistoryPairProbe.self u p)).1.symm ▸ HistoryPairProbe.self v p⟩
    rintro ⟨l,n,b⟩
    exact ⟨l,0,(unique b (HistoryPairProbe.self v p)).1.symm ▸ HistoryPairProbe.self u p⟩
  exact (HistoryHorizon.original h g a F (by simp [Named,z,Ne.symm z]) o).2.1 c

#print axioms self
#print axioms unary
end HistoryPairProbe
end Envelope

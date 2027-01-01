import DeletionLaw
namespace Envelope
namespace HistoryDeletion
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry
variable {on detour : Bool}

def Failure (k m n : Nat) (Q P : Policy) (I : Nat → Prop) (X Y : Graph) :=
  Fits k I ∧ ∃ B x y, Box I X B ∧ Box I Y B ∧ DAG X ∧ DAG Y ∧
    CoverDAG.Deletes I X Y x y ∧ ¬Transfer m n Q P I X Y

theorem failure : ¬Cuts k m n Q P ↔ ∃ I X Y, Failure k m n Q P I X Y := by
  constructor
  · intro h
    apply Classical.byContradiction
    intro z
    apply h
    intro I X Y B x y a b c r s e
    exact Classical.byContradiction fun t => z ⟨I,X,Y,a,B,x,y,b,c,r,s,e,t⟩
  rintro ⟨I,X,Y,a,B,x,y,b,c,r,s,e,t⟩ h
  exact t (h _ _ _ _ _ _ a b c r s e)

theorem sharp (h : HistoryBudget.cutoff m n T S=some k) :
    2≤k ∧ ∃ I X Y, Failure k m n (listed T) (listed S) I X Y ∧
      ∀ i, Fits i I → k≤i := by
  have t := failure.mp (fun y => Nat.lt_irrefl k ((threshold h k).mp y))
  obtain ⟨I,X,Y,r⟩ := t
  refine ⟨Nat.le_of_not_lt fun z => Nat.lt_irrefl k ((threshold h k).mp
    (cuts.mpr (trivialCap z))),I,X,Y,r,?_⟩
  intro i a
  exact Nat.le_of_not_lt fun l =>
    failure.mpr ⟨I,X,Y,a,r.2⟩ ((threshold h i).mpr l)

def emit (detour on : Bool) : List (Nat × Nat) :=
  [(0,2),(3,1)] ++ (if detour then [(2,4),(4,3)] else []) ++
    (if on then [(2,3)] else [])

theorem emitLaw : (i,j)∈emit detour on ↔ chain detour on i j := by
  cases detour <;> cases on <;> simp [emit,chain,or_assoc]

#print axioms failure
#print axioms sharp
#print axioms emitLaw
end HistoryDeletion
end Envelope

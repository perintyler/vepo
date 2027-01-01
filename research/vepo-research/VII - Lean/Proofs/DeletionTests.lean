import DeletionScore
namespace Envelope
namespace HistoryDeletion
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry
variable {on detour : Bool}

def Transfer (m n : Nat) (Q P : Policy) (I : Nat → Prop) (X Y : Graph) :=
  (∀ u, Q u → AtMost m I (row I X) (row I Y) u) →
    ∀ w, P w → AtMost n I (row I X) (row I Y) w

def Cuts (k m n : Nat) (Q P : Policy) :=
  ∀ (I : Nat → Prop) (X Y : Graph) B x y, Fits k I → Box I X B → Box I Y B →
    DAG X → DAG Y → CoverDAG.Deletes I X Y x y → Transfer m n Q P I X Y

def Graphs (k m n : Nat) (Q P : Policy) :=
  ∀ (I : Nat → Prop) (X Y : Graph) B, Fits k I → Box I X B → Box I Y B →
    DAG X → DAG Y → Transfer m n Q P I X Y

theorem graphsOf (t : HistoryJoin.Tests k m n Q P) : Graphs k m n Q P :=
  fun I _ _ B a h g _ _ => t I _ _ B a (cut h) (cut g) (Rewire.units ..) (Rewire.units ..)

theorem cutsOf (t : Graphs k m n Q P) : Cuts k m n Q P :=
  fun I X Y B _ _ a h g r s _ => t I X Y B a h g r s

theorem simple (t : Cuts k m n Q P) (l : 2≤k) (d : Bool) :
    Transfer m n Q P Visible (chain d true) (chain d false) :=
  t _ _ _ _ _ _ (HistoryZero.fit l) (box d true) (box d false)
    (dag d true) (dag d false) (deletion d)

theorem needed (t : Cuts k m n Q P) : HistoryZero.Needed k Q P := by
  rintro l ⟨w,p,r⟩
  apply Classical.byContradiction
  intro z
  apply isolated (n:=n) r
  refine simple t l false ?_ w p
  intro v q E u a b _
  exact (HistoryShape.alone (cut (box false true)) (cut (box false false))
    (fun h => z ⟨v,q,h⟩)).mpr (HistoryCover.units (Rewire.units ..) (Rewire.units ..)) E u a b

theorem small (t : Cuts k m n Q P) (a : m≤1) (b : 2≤n) : HistoryDirect.Small k P := by
  by_cases l : k<2
  · exact .inl l
  exact .inr fun w p r => binary r b
    (simple t (Nat.le_of_not_lt l) true (fun v _ => HistoryJoin.raise a (unary v)) w p)

#print axioms graphsOf
#print axioms cutsOf
#print axioms simple
#print axioms needed
#print axioms small
end HistoryDeletion
end Envelope

import DeepLift
namespace Envelope
namespace HistoryDeepGraph
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryLong HistoryDeep
variable {on detour : Bool}

def Instance (d m n : Nat) (Q P : Policy) (I : Nat → Prop) (X Y : Graph) :=
  (∀ u, Q u → Limited d m I (row I X) (row I Y) u) →
    ∀ w, P w → AtMost n I (row I X) (row I Y) w

def Cuts (d k m n : Nat) (Q P : Policy) :=
  ∀ (I : Nat → Prop) (X Y : Graph) B x y, Fits k I → Box I X B → Box I Y B →
    DAG X → DAG Y → CoverDAG.Deletes I X Y x y → Instance d m n Q P I X Y

def Graphs (d k m n : Nat) (Q P : Policy) :=
  ∀ (I : Nat → Prop) (X Y : Graph) B, Fits k I → Box I X B → Box I Y B →
    DAG X → DAG Y → Instance d m n Q P I X Y

theorem changed (k : Nat) (m : Mixed w) (l : 2≤n) :
    ¬AtMost n Visible (history k true) (history k false) w := by
  intro u
  have h := cut (box k true)
  have g := cut (box k false)
  have q := (HistoryJoin.complete h g l).mp u
  have p : Mixed [0,1] := mixedLaw.mp (by decide)
  obtain ⟨v,s,b,f,r⟩ := generate (u:=w) (v:=[0,1]) p (by decide)
    (mixedLaw.mpr m) (fun _ => rfl)
  have y := ((HistoryShape.law h g m).mp q).2 v s b
  have z : Exact (history k true) (history k false) [0,1] := by
    simpa using transportScores r b p y id (by simp [Over,Visible])
  have := (unique ((z _ _).mp (HistoryDeepGraph.pair k true))
    (HistoryDeepGraph.pair k false)).2
  simp [left] at this

theorem graphsOf (t : Transfer d k m n Q P) : Graphs d k m n Q P :=
  fun I _ _ B a h g _ _ => t I _ _ B a (cut h) (cut g) (Rewire.units ..) (Rewire.units ..)

theorem cutsOf (t : Graphs d k m n Q P) : Cuts d k m n Q P :=
  fun I X Y B _ _ a h g r s _ => t I X Y B a h g r s

theorem necessary (l : 2≤n) (t : Cuts d k m n Q P) : HistoryDirect.Small k P := by
  by_cases a : k<2
  · exact .inl a
  have h := t _ _ _ _ _ _ (fit (by omega)) (box (d+1) true) (box (d+1) false)
    (dag _ true) (dag _ false) (deletion (by omega))
  exact .inr fun w p z => HistoryDeepGraph.changed (d+1) z l
    (h (fun _ _ => HistoryDeepGraph.hidden (by omega)) w p)

theorem cuts (l : 2≤n) : Cuts d k m n Q P ↔ HistoryDirect.Small k P :=
  ⟨necessary l,fun t => cutsOf (graphsOf ((HistoryDeep.law l).mpr t))⟩

theorem graphs (l : 2≤n) : Graphs d k m n Q P ↔ HistoryDirect.Small k P :=
  ⟨fun t => necessary l (cutsOf t),fun t => graphsOf ((HistoryDeep.law l).mpr t)⟩

#print axioms changed
#print axioms graphsOf
#print axioms cutsOf
#print axioms necessary
#print axioms cuts
#print axioms graphs
end HistoryDeepGraph
end Envelope

import ReachFreeFull
namespace Envelope
namespace HistoryReachFree
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown
variable {F f D : Nat → Nat} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

variable {on : Bool}

def sites (x : Nat) := x=1 ∨ x=3

def arc (on : Bool) (x y : Nat) :=
  (x=3 ∧ (y=0 ∨ y=2)) ∨ (x=2 ∧ y=1 ∧ on=true) ∨ (x=1 ∧ y=0)

theorem box : Rewire.Box sites (arc on) 4 := by
  constructor <;> simp only [arc,sites] <;> intros <;> omega

theorem descent (r : Route (arc on) x y n) : y+n≤x := by
  induction r with
  | self i => omega
  | step e _ ih => unfold arc at e;omega

theorem acyclic : DAG (arc on) := by
  intro i n r
  have := descent r
  omega

theorem arcCap (l : 2≤C) : Ceiling C sites (row sites (arc on)) := by
  rintro x y p ⟨n,q,r⟩
  by_cases a : n≤C
  · exact Nat.le_trans ((Copies.shortest (H:=row sites (arc on)) (x:=x) (c:=y)
      ⟨n,q,r⟩).2 _ ⟨q,r⟩) a
  have := descent r
  have e : x=3 ∧ y=0 := by unfold sites at p;omega
  obtain ⟨rfl,rfl⟩ := e
  have b : row sites (arc on) 3 0 1 := ⟨p,.step (by simp [arc]) (.self _)⟩
  exact Nat.le_trans ((Copies.shortest ⟨1,b⟩).2 _ b) (by omega)

theorem gap : ¬Leaves.ReachEq sites (row sites (arc true)) (row sites (arc false)) := by
  intro r
  have v : sites 3 := by simp [sites]
  have w : sites 1 := by simp [sites]
  have g : Reach (row sites (arc true)) 3 1 :=
    ⟨2,v,.step (y:=2) (by simp [arc]) (.step (by simp [arc]) (.self _))⟩
  obtain ⟨n,_,p⟩ := (r _ _ v w).mp g
  cases p with
  | step e t =>
    cases t with
    | self => simp [arc] at e
    | step a _ => simp [arc] at e a;omega

#print axioms box
#print axioms descent
#print axioms acyclic
#print axioms arcCap
#print axioms gap
end HistoryReachFree
end Envelope

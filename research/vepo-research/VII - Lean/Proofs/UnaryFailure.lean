import UnaryDecision
namespace Envelope
namespace HistoryUnarySolve
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases
variable {F f : Nat → Nat} {A C D : Word}

def miss (d k : Nat) (T S : List Word) :=
  (HistorySolver.project k S).find? fun v => !(T.any fun u => candidate d u v)

theorem noneLaw : miss d k T S=none ↔ Transfer d k 1 1 (listed T) (listed S) := by
  rw [← HistoryUnarySolve.law,miss,List.find?_eq_none,check,List.all_eq_true]
  simp

theorem reject (p : miss d k T S=some v) :
    let I := members v
    let H := denseRow v true
    let G := denseRow v false
    let B := center v+2*v.sum+3
    Targets k (listed S) v ∧ Fits k I ∧ Bound I H B ∧ Bound I G B ∧
    UnitRows I H ∧ UnitRows I G ∧
    (∀ u∈T, Limited d 1 I H G u) ∧ ¬(∀ w∈S, AtMost 1 I H G w) := by
  have t := HistorySolver.member (List.mem_of_find?_eq_some p)
  have c := List.find?_some p
  refine ⟨t,HistoryInterface.capLaw.mpr t.2.1,boxed ..,boxed ..,unitsDense ..,unitsDense ..,?_,?_⟩
  · intro u a
    apply HistoryMutual.hidden
    intro b
    have y : T.any (fun u => candidate d u v)=true :=
      List.any_eq_true.mpr ⟨u,a,(candidateLaw t.1).mpr b⟩
    simp [y] at c
  intro r
  obtain ⟨i,x,j,y,e⟩ := t.1
  have b : Mark v i j := ⟨x,y,e⟩
  obtain ⟨u,⟨m,w,q,h⟩,f,rfl⟩ := t.2.2
  have z := HistoryBoth.extract (boxed _ true) (boxed _ false) (r _ q) h m f (fun _ a => a)
  exact (HistoryMutual.change b).2 ((z _).mp (HistoryMutual.change b).1)

#print axioms noneLaw
#print axioms reject
end HistoryUnarySolve
end Envelope

import CyclePair
namespace Envelope
namespace HistoryAcyclic
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth
variable {on detour : Bool}

theorem fullPair (h : Bound I H B) (g : Bound I G B) (r : UnitRows I H) (s : UnitRows I G)
    (l : 2≤d) (t : Limited d 1 I H G [0,0,1]) : AtMost 1 I H G [0,1] := by
  apply (remaining h g r s (by omega) t).mpr
  have a := (HistoryHorizon.pairOne h g l).mp t
  have f : Face [0,0,1] [0,1] := .inr ⟨fun _ => true,by decide⟩
  have b := HistoryBoth.extract h g a f (mixedLaw.mp (by decide))
  intro x y p q _ _ _
  simpa [name2] using b (name2 x y) (by simp [Over,name2,p,q])

theorem rows (a : 2≤k) : Transfer d k 1 1 skew pairTest ↔ 2≤d := by
  constructor
  · intro t
    exact Nat.le_of_not_gt fun e => lowerRows (by omega) a t
  intro l I H G B _ h g r s t w p
  simp [pairTest,listed] at p
  subst w
  exact fullPair h g r s l (t _ (by simp [skew,listed]))

theorem acyclic {X : Graph} (r : DAG X) : Mutual I (row I X) G := by
  rintro x y _ _ z ⟨i,p,u⟩ ⟨j,_,v⟩
  have := r x _ (Rewire.append u v)
  have e : i=0 := by omega
  subst i
  exact (z ((Rewire.units I X).zero _ _ ⟨p,u⟩)).elim

theorem graphUpper (l : 1≤d) (b : 1≤m) (e : n≤1) :
    HistoryDeepGraph.Graphs d k m n skew pairTest := by
  intro I X Y B _ h g r _ t w p
  simp [pairTest,listed] at p
  subst w
  have u := HistoryHorizon.lower b (t [0,0,1] (by simp [skew,listed]))
  exact HistoryJoin.raise e ((remaining (cut h) (cut g) (Rewire.units ..)
    (Rewire.units ..) l u).mpr (acyclic r))

theorem empty (t : Limited 0 0 I H G w) : Limited 0 m I H G w := by
  intro E a b c _ f
  apply t E a b c _ f
  obtain ⟨u,l,q⟩ := f
  have e : u=[] := List.eq_nil_of_length_eq_zero (by omega)
  subst u
  intro i p
  exact (List.not_mem_nil (q i p)).elim

theorem zero (d : HistoryDeepGraph.Cuts 0 k m n Q P) : Transfer 0 k m n Q P := by
  have u : HistoryDeepGraph.Cuts 0 k 0 n Q P :=
    fun I X Y B i j f h g r s e t =>
      d I X Y B i j f h g r s e (fun _ p => empty (t _ p))
  exact fun I H G B f h g r s t => HistoryBudgetGraph.zeroCuts.mp u I H G B f h g r s
    (fun _ p => HistoryHorizon.lower (Nat.zero_le _) (t _ p))

#print axioms fullPair
#print axioms rows
#print axioms acyclic
#print axioms graphUpper
#print axioms empty
#print axioms zero
end HistoryAcyclic
end Envelope

import DeepFork
namespace Envelope
namespace HistoryDeep
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryLong
variable {on detour : Bool}

theorem changed (e : i+j≠k+t) (m : Mixed w) (l : 2≤n) :
    ¬AtMost n Visible (fork i j) (fork k t) w := by
  intro u
  have h := HistoryDeep.bound i j
  have g := HistoryDeep.bound k t
  have q := (HistoryJoin.complete h g l).mp u
  have p : Mixed [0,1] := mixedLaw.mp (by decide)
  obtain ⟨v,s,b,f,r⟩ := generate (u:=w) (v:=[0,1]) p (by decide)
    (mixedLaw.mpr m) (fun _ => rfl)
  have y := ((HistoryShape.law h g m).mp q).2 v s b
  have z : Exact (fork i j) (fork k t) [0,1] := by
    simpa using transportScores r b p y id (by simp [Over,Visible])
  exact e (unique ((z _ _).mp (HistoryDeep.pair i j)) (HistoryDeep.pair k t)).2

theorem law (l : 2≤n) :
    Transfer d k m n Q P ↔ HistoryDirect.Small k P := by
  constructor
  · intro u
    by_cases a : k<2
    · exact .inl a
    let x := d+1
    have t : d<x := by unfold x;omega
    have h := u _ _ _ _ (fit (by omega)) (HistoryDeep.bound x x) (HistoryDeep.bound (x+1) x)
      (HistoryDeep.unit (by omega) (by omega)) (HistoryDeep.unit (by omega) (by omega))
    have r : ∀ w, Q w → Limited d m Visible (fork x x) (fork (x+1) x) w :=
      fun _ _ => HistoryDeep.hidden t t (by omega) t
    exact .inr fun w p z => HistoryDeep.changed (by omega : x+x≠x+1+x) z l (h r w p)
  intro h I H G C t b g r s _ w p
  exact (HistoryLong.law (d:=d) (k:=k) (m:=m) (P:=P) (Q:=fun _ => False)
    (B:=0) l (fun _ f => f.elim)).mpr h _ _ _ _ t b g r s (fun _ f => f.elim) w p

theorem everyWord (d m : Nat) (l : 2≤n) (a : 2≤k) (p : Active P) :
    ¬Transfer d k m n Full P := by
  rw [HistoryDeep.law l]
  obtain ⟨w,b,t⟩ := p
  intro e
  exact e.elim (Nat.not_lt_of_ge a) (fun h => h w b t)

#print axioms changed
#print axioms law
#print axioms everyWord
end HistoryDeep
end Envelope

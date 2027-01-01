import LongHidden
namespace Envelope
namespace HistoryLong
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon
variable {on detour : Bool}

theorem pair (k : Nat) : Best (chain k) [0,1] 1 k := by
  refine ⟨⟨k,0,by simp [chain,Visible],⟨0,0,by simp [chain,Visible],rfl,rfl⟩,rfl⟩,?_⟩
  rintro i m ⟨_,_,p,⟨_,_,q,t,rfl⟩,rfl⟩
  simp only [Sum] at t
  unfold chain at p q
  unfold Before
  omega

theorem changed (e : k≠j) (m : Mixed w) (l : 2≤n) :
    ¬AtMost n Visible (chain k) (chain j) w := by
  intro u
  have q := (HistoryJoin.complete (bound k) (bound j) l).mp u
  have p : Mixed [0,1] := mixedLaw.mp (by decide)
  obtain ⟨v,s,b,f,r⟩ := generate (u:=w) (v:=[0,1]) p (by decide)
    (mixedLaw.mpr m) (fun _ => rfl)
  have y := ((HistoryShape.law (bound k) (bound j) m).mp q).2 v s b
  have h : Exact (chain k) (chain j) [0,1] := by
    simpa using transportScores r b p y id (by simp [Over,Visible])
  exact e (unique ((h _ _).mp (pair k)) (pair j)).2

theorem law (l : 2≤n) (len : ∀ w, Q w → w.length≤B) :
    Transfer d k m n Q P ↔ HistoryDirect.Small k P := by
  constructor
  · intro u
    by_cases a : k<2
    · exact .inl a
    let x := B*d+1
    have h := u _ _ _ _ (fit (by omega)) (bound x) (bound (x+1))
      (unit (by unfold x;omega)) (unit (by omega))
    have r : ∀ w, Q w → Limited d m Visible (chain x) (chain (x+1)) w := by
      intro w p
      have := Nat.mul_le_mul_right d (len w p)
      apply hidden <;> unfold x <;> omega
    exact .inr fun w p z => changed (by omega : x≠x+1) z l (h r w p)
  rintro (a|a) I H G C t h g r s _ w p
  · exact trivialCap (m:=0) (Q:=fun _ => False) (P:=P) a _ _ _ _ t h g r s
      (fun _ j => j.elim) _ p
  intro E q b c _
  exact (HistoryShape.alone h g (a w p)).mpr (units r s) E q b c

theorem finite (l : 2≤n) :
    Transfer d k m n (listed T) P ↔ HistoryDirect.Small k P := by
  apply HistoryLong.law (B:=(T.map List.length).sum) l
  intro w p
  exact HistoryShape.limit (List.mem_map_of_mem (f:=List.length) p)

#print axioms pair
#print axioms changed
#print axioms law
#print axioms finite
end HistoryLong
end Envelope

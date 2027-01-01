import DifferentSize
namespace Envelope
namespace HistoryDifferent
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses
variable {F f D : Nat → Nat} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

abbrev Plan := Tree (Nat × Nat) (Bool × Bool) Bool

def OK (C : Nat) (f g : Nat → Bool) (result : Bool) : Plan → Nat → Prop
  | .stop v,_ => v=result
  | .ask _ _,0 => False
  | .ask (x,y) step,k+1 => (1≤x ∧ x≤2*C+1) ∧ (1≤y ∧ y≤2*C+1) ∧
    OK C f g result (step (f x,g y)) k

def Box (C k : Nat) (s : Plan) (a b c d : Nat) :=
  ∀ i j, a≤i → i<b → c≤j → j<d → OK C (bit i) (bit j) (decide (i=j)) s k

theorem flipBox (p : FitsBox k a b c d) : FitsBox k c d a b := by
  simp only [FitsBox,Nat.min_comm d b,Nat.max_comm c a] at *
  exact ⟨p.1, fun h => ⟨(p.2 h).1.symm,(p.2 h).2.symm⟩⟩

theorem terminal {v : Bool} (p : Box C k (.stop v) a b c d) : FitsBox k a b c d := by
  have z : 0<limit k := Nat.lt_of_lt_of_le (Nat.two_pow_pos _) (Nat.le_max_left ..)
  unfold FitsBox
  by_cases h : max a c<min b d
  · let i := max a c
    have eq : ∀ j t, a≤j → j<b → c≤t → t<d → j=t := by
      intro j t e f g l
      have y : v=decide (i=i) := p i i (by unfold i;omega) (by unfold i;omega)
        (by unfold i;omega) (by unfold i;omega)
      have w : v=decide (j=t) := p j t e f g l
      simpa using w.symm.trans y
    have t := eq a c (by omega) (by omega) (by omega) (by omega)
    have u := eq (b-1) c (by omega) (by omega) (by omega) (by omega)
    have r := eq a (d-1) (by omega) (by omega) (by omega) (by omega)
    omega
  omega

theorem lower {s : Plan} (p : Box C k s a b c d) : FitsBox k a b c d := by
  induction s generalizing k a b c d with
  | stop v => exact terminal p
  | ask q step ih =>
    obtain ⟨x,y⟩ := q
    cases k with
    | zero =>
      by_cases h : a<b ∧ c<d
      · exact False.elim (show False from p a c (by omega) h.1 (by omega) h.2)
      unfold FitsBox;omega
    | succ k =>
      have child (r t : Bool) :
          FitsBox k (if r then a else max a (x-1)) (if r then min b (x-1) else b)
            (if t then c else max c (y-1)) (if t then min d (y-1) else d) := by
        apply ih (r,t)
        intro i j e f g h
        have u : a≤i ∧ i<b ∧ bit i x=r := by
          cases r <;> simp [bit] at e f ⊢ <;> omega
        have v : c≤j ∧ j<d ∧ bit j y=t := by
          cases t <;> simp [bit] at g h ⊢ <;> omega
        have z := (p i j u.1 u.2.1 v.1 v.2.1).2.2
        rw [u.2.2,v.2.2] at z
        exact z
      rcases Nat.le_total (x-1) (y-1) with h|h
      · exact pack h (child true true) (child false true) (child false false)
      exact flipBox (pack h (flipBox (child true true)) (flipBox (child true false))
        (flipBox (child false false)))

#print axioms flipBox
#print axioms terminal
#print axioms lower
end HistoryDifferent
end Envelope

import PairedKey
namespace Envelope
namespace HistoryLosses
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired
variable {F f D : Nat → Nat} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

abbrev Dual := Tree Nat (Option Bool × Option Bool) Bool

def Good (C : Nat) (f g : Nat → Bool) (b : Bool) : Dual → Nat → Nat → Nat → Prop
  | .stop v,_,_,_ => v=b
  | .ask _ _,_,_,0 => False
  | .ask L step,e,d,k+1 =>
    (1≤L ∧ L≤2*C+1) ∧
    Good C f g b (step (some (f L),some (g L))) e d k ∧
    (0<e → Good C f g b (step (none,some (g L))) (e-1) d k) ∧
    (0<d → Good C f g b (step (some (f L),none)) e (d-1) k) ∧
    (0<e → 0<d → Good C f g b (step (none,none)) (e-1) (d-1) k)

def combine : Option Bool × Option Bool → Option (Bool × Bool)
  | (some l,some r) => some (l,r)
  | _ => none

def paired : RetryTest → Dual
  | .stop b => .stop b
  | .ask L step => .ask L fun a => paired (step (HistoryLosses.combine a))

variable {f g : Nat → Bool} {b : Bool} {s : RetryTest} {R : Dual}

theorem upper (p : Retry.Robust (both f g) b s i k)
    (a : HistoryPaired.Safe C (both f g) s i) (l : e+d≤i) :
    Good C f g b (paired s) e d k := by
  induction s generalizing e d i k with
  | stop => exact p
  | ask L step ih =>
    cases k with
    | zero => exact (show False from p).elim
    | succ k =>
      refine ⟨a.1,ih _ p.1 a.2.1 l,?_,?_,?_⟩
      · intro h;exact ih _ (p.2 (by omega)) (a.2.2 (by omega)) (by omega)
      · intro h;exact ih _ (p.2 (by omega)) (a.2.2 (by omega)) (by omega)
      intro h q;exact ih _ (p.2 (by omega)) (a.2.2 (by omega)) (by omega)

#print axioms upper
end HistoryLosses
end Envelope

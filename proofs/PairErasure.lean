import PairRetryLaw
namespace Envelope
namespace HistoryPairRetry
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead
variable {F f D : Nat → Nat} {C lo hi fuel e : Nat} {reply : Nat → Bool} {U : Extension}

inductive Screen (f : Nat → Bool) : Word → List (Option Bool) → Nat → Prop
  | stop : Screen f [] [] 0
  | keep {q w u e} : Screen f w u e → Screen f (q::w) (some (f q)::u) e
  | drop {q w u e} : Screen f w u e → Screen f (q::w) (none::u) (e+1)

theorem shared {f g : Nat → Bool} {log : List (Option Bool)}
    (p : Screen f w log e) (r : Screen g w log i) (h : f j≠g j) : w.count j≤e := by
  induction p generalizing i with
  | stop => simp
  | @keep q w u e p ih =>
    generalize a : f q=b at r
    cases r with
    | keep t =>
      have v : q≠j := by intro b;subst q;exact h a
      simpa [List.count_cons,v] using ih t
  | drop _ ih =>
    cases r with
    | drop t =>
      rw [List.count_cons]
      have := ih t
      split <;> omega

theorem hide {f g : Nat → Bool} (z : ∀ q, q≠j → f q=g q) (w : Word) :
    ∃ log, Screen f w log (w.count j) ∧ Screen g w log (w.count j) := by
  induction w with
  | nil => exact ⟨[],.stop,.stop⟩
  | cons q w ih =>
    obtain ⟨u,p,r⟩ := ih
    by_cases a : q=j
    · subst q
      rw [List.count_cons_self]
      exact ⟨_,.drop p,.drop r⟩
    simp only [List.count_cons,beq_iff_eq,a,ite_false,Nat.add_zero]
    exact ⟨some (f q)::u,.keep p,by rw [z q a];exact .keep r⟩

#print axioms shared
#print axioms hide
end HistoryPairRetry
end Envelope

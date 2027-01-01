import PairBlock
namespace Envelope
namespace HistoryPairRetry
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead
variable {F f D : Nat → Nat} {C lo hi fuel e : Nat} {reply : Nat → Bool} {U : Extension}

variable {log : List (Option Bool)} {f g : Nat → Bool}

def matchesLog (f : Nat → Bool) : Word → List (Option Bool) → Bool
  | [],[] => true
  | _::w,none::u => matchesLog f w u
  | q::w,some b::u => (f q==b) && matchesLog f w u
  | _,_ => false

theorem logLaw (a : Screen f w log i) :
    matchesLog g w log=true ↔ Screen g w log i := by
  induction a with
  | stop => exact iff_of_true rfl .stop
  | drop a ih =>
    rw [matchesLog,ih]
    exact ⟨.drop,fun b => by cases b;assumption⟩
  | @keep q w u e p ih =>
    rw [matchesLog,Bool.and_eq_true,beq_iff_eq,ih]
    constructor
    · rintro ⟨h,b⟩
      rw [← h]
      exact .keep b
    intro t
    generalize h : f q=b at t ⊢
    cases t
    exact ⟨rfl,by assumption⟩

theorem lift (a : Screen f w log i) (l : ∀ q∈w, f q=g q) : Screen g w log i := by
  induction a with
  | stop => exact .stop
  | drop _ ih => exact .drop (ih (fun _ m => l _ (List.mem_cons_of_mem _ m)))
  | @keep q w u e p ih =>
    rw [l _ (by simp)]
    exact .keep (ih (fun _ m => l _ (List.mem_cons_of_mem _ m)))

theorem uniqueScore (a : lo≤n) (b : n≤hi) (p : lo≤t) (q : t≤hi) (z : i≤e)
    (u : Screen (answer x c n) (block e lo hi x c) log i)
    (v : Screen (answer x c t) (block e lo hi x c) log i) : n=t := by
  by_cases h : n=t
  · exact h
  have l := contains (e:=e) (x:=x) (c:=c) (j:=min n t) (by omega : lo≤min n t)
    (by omega : min n t<hi)
  have d : answer x c n (HistoryPairRead.length x c (min n t))≠
      answer x c t (HistoryPairRead.length x c (min n t)) := by
    intro eq
    unfold answer HistoryPairRead.length at eq
    rcases Nat.lt_or_gt_of_ne h with b|b
    · have z := of_decide_eq_true (eq ▸ (show decide (n+HistoryPairRead.offset x c <
        min n t+HistoryPairRead.offset x c+1)=true from decide_eq_true (by omega)) :
        decide (t+HistoryPairRead.offset x c < min n t+HistoryPairRead.offset x c+1)=true)
      omega
    have z := of_decide_eq_true (eq.symm ▸ (show decide (t+HistoryPairRead.offset x c <
        min n t+HistoryPairRead.offset x c+1)=true from decide_eq_true (by omega)) :
        decide (n+HistoryPairRead.offset x c < min n t+HistoryPairRead.offset x c+1)=true)
    omega
  have := shared u v d
  omega

#print axioms logLaw
#print axioms lift
#print axioms uniqueScore
end HistoryPairRetry
end Envelope

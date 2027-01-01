import PairScreen
namespace Envelope
namespace HistoryPairRetry
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead
variable {F f D : Nat → Nat} {C lo hi fuel e : Nat} {reply : Nat → Bool} {U : Extension}

def queries (C e x y c : Nat) :=
  block e (bottom y c) (HistoryPairRead.top C y c) x c

def read (C e x y c : Nat) (log : List (Option Bool)) :=
  let lo := bottom y c
  let hi := HistoryPairRead.top C y c
  (List.range' lo (hi+1-lo)).find? fun n =>
    matchesLog (answer x c n) (queries C e x y c) log

def Fixed (C e k : Nat) (qs : Nat → Nat → Nat → Word)
    (decode : Nat → Nat → Nat → List (Option Bool) → Option Nat) :=
  ∀ (I : Nat → Prop) H B x y c n reply, Bound I H B → UnitRows I H → Ceiling C I H →
    I x → I y → c≠x → Best H [x,y] c n → Recorded H B x y c C reply →
    (qs x y c).length≤k ∧ (∀ j∈qs x y c, 1≤j ∧ j≤2*C+1) ∧
      ∀ log i, i≤e → Screen reply (qs x y c) log i → decode x y c log=some n

theorem batch (l : (2*C-2)*(e+1)≤k) : Fixed C e k (queries C e) (read C e) := by
  intro I H B x y c n f h u a p q z b r
  have t := HistoryPairRead.range u p q z b a
  have g : HistoryPairRead.top C y c≤2*C := by unfold HistoryPairRead.top;split <;> omega
  have v : ∀ j∈queries C e x y c, 1≤j ∧ j≤2*C+1 :=
    fun _ m => HistoryPairRetry.valid g m
  refine ⟨?_,v,?_⟩
  · rw [queries,blockLength]
    apply Nat.le_trans _ l
    apply Nat.mul_le_mul_right
    unfold HistoryPairRead.top bottom
    split <;> omega
  intro log i t' o
  have y' := HistoryPairRetry.lift (g:=answer x c n) o
    (fun j m => code h u p q z b r (v _ m).1 (v _ m).2)
  unfold read
  dsimp only
  cases d : List.find? _ _ with
  | none =>
    have m : n∈List.range' (bottom y c) (HistoryPairRead.top C y c+1-bottom y c) :=
      List.mem_range'.mpr ⟨n-bottom y c,by omega,by omega⟩
    exact (List.find?_eq_none.mp d _ m ((logLaw o).mpr y')).elim
  | some j =>
    obtain ⟨_,f,rfl⟩ := List.mem_range'.mp (List.mem_of_find?_eq_some d)
    have v' := List.find?_some d
    have c' := (logLaw o).mp v'
    exact congrArg some (uniqueScore t.1 t.2 (by omega) (by omega) t' y' c').symm

#print axioms batch
end HistoryPairRetry
end Envelope

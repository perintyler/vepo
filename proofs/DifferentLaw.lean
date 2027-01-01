import DifferentUpper
namespace Envelope
namespace HistoryDifferent
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses
variable {F f D : Nat → Nat} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

def Tests (C k : Nat) (policy : Nat → Nat → Nat → Plan) (endOnly : Bool) :=
  ∀ (I : Nat → Prop) B x y c H G i j f g, (endOnly=true → c=y) →
    Known C I B x y c H i f → Known C I B x y c G j g →
    OK C f g (decide (i=j)) (policy x y c) k

def size (C : Nat) (endOnly : Bool) := if endOnly then C else 2*C-1

def strategy (C k x y c : Nat) :=
  HistoryDifferent.choose C (HistoryPairRead.offset x c) k (bottom y c) (size C (decide (c=y)))

variable {endOnly : Bool}

theorem sufficient (l : size C endOnly≤limit k) :
    HistoryDifferent.Tests C k (HistoryDifferent.strategy C k) endOnly := by
  intro I B x y c H G i j f g a p q
  have u := HistoryDifferent.recorded p
  have v := HistoryDifferent.recorded q
  obtain ⟨_,r,w,z,t,b,h,_⟩ := p
  obtain ⟨_,r',w',_,_,_,h',_⟩ := q
  obtain ⟨l₁,b₁⟩ := HistoryPairRead.range r z t b h w
  obtain ⟨l₂,b₂⟩ := HistoryPairRead.range r' z t b h' w'
  apply solves u v l₁ l₂
  all_goals
    unfold HistoryPairRead.top at b₁ b₂
    unfold bottom at *
    unfold size at *
    cases endOnly <;> by_cases eq : c=y <;> simp [eq,Ne.symm] at * <;> omega

theorem necessary {s : Nat → Nat → Nat → Plan} (p : HistoryDifferent.Tests C k s endOnly) :
    size C endOnly≤limit k := by
  cases endOnly with
  | false =>
    have h : Box C k (s 0 1 2) 2 (2*C+1) 2 (2*C+1) := by
      intro i j a b c d
      obtain ⟨H,u⟩ := HistoryPaired.known (C:=C) a (by omega)
      obtain ⟨G,v⟩ := HistoryPaired.known (C:=C) c (by omega)
      exact p _ _ _ _ _ _ _ _ _ _ _ (by simp) u v
    have := (HistoryDifferent.lower h).1
    simp only [size,Bool.false_eq_true,ite_false]
    omega
  | true =>
    have h : Box C k (s 0 1 1) 1 (C+1) 1 (C+1) := by
      intro i j a b c d
      exact p _ _ _ _ _ _ _ _ _ _ _ (fun _ => rfl)
        (HistoryEndpoint.known a (by omega)) (HistoryEndpoint.known c (by omega))
    simpa [size] using (HistoryDifferent.lower h).1

theorem law : (∃ s, HistoryDifferent.Tests C k s endOnly) ↔ size C endOnly≤limit k :=
  ⟨fun ⟨_,p⟩ => HistoryDifferent.necessary p,fun h => ⟨_,HistoryDifferent.sufficient h⟩⟩

theorem contrast : (∃ s, HistoryDifferent.Tests 5 3 s false) ∧
    (¬∃ s, HistoryDifferent.Tests 5 2 s false) ∧ (¬∃ s, HistoryPaired.Tests 5 0 3 s) := by
  rw [law,law,HistoryPaired.law]
  decide +kernel

#print axioms sufficient
#print axioms necessary
#print axioms law
#print axioms contrast
end HistoryDifferent
end Envelope

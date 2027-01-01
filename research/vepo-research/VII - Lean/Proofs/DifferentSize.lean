import EndpointLaw
namespace Envelope
namespace HistoryDifferent
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses
variable {F f D : Nat → Nat} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

def wide : Nat → Nat
  | 0 => 0
  | k+1 => 3^k

def limit (k : Nat) := max (2^k) (wide k)

theorem stepSize (k : Nat) :
    2*limit k≤limit (k+1) ∧ 3*wide k≤wide (k+1) ∧
    limit k≤wide (k+1) ∧ limit k+wide k≤wide (k+1) := by
  cases k with
  | zero => decide
  | succ k =>
    have l : 2^k≤3^k := Nat.pow_le_pow_left (by decide) _
    simp only [limit,wide,Nat.pow_succ]
    omega

def FitsBox (k a b c d : Nat) :=
  let n := min b d - max a c
  n≤limit k ∧ (wide k<n → a=c ∧ b=d)

theorem addCuts (l h x y : Nat) (o : x≤y) :
    h-l=min h x-l + (min h y-max l x) + (h-max l y) := by omega

theorem pack (order : x≤y)
    (p : FitsBox k a (min b x) c (min d y))
    (q : FitsBox k (max a x) b c (min d y))
    (r : FitsBox k (max a x) b (max c y) d) :
    FitsBox (k+1) a b c d := by
  let u := min (min b x) (min d y) - max a c
  let v := min b (min d y) - max (max a x) c
  let w := min b d - max (max a x) (max c y)
  have sum : min b d-max a c = u+v+w := by
    have p₁ : min (min b x) (min d y)=min (min b d) x := by omega
    have p₂ : max (max a x) (max c y)=max (max a c) y := by omega
    have p₃ : max (max a x) c=max (max a c) x := by omega
    unfold u v w
    rw [p₁,p₂,p₃,← Nat.min_assoc b d y]
    exact addCuts _ _ _ _ order
  change u≤limit k ∧ (wide k<u → a=c ∧ min b x=min d y) at p
  change v≤limit k ∧ (wide k<v → max a x=c ∧ b=min d y) at q
  change w≤limit k ∧ (wide k<w → max a x=max c y ∧ b=d) at r
  obtain ⟨l,m,n,t⟩ := stepSize k
  have h : wide (k+1)≤limit (k+1) := Nat.le_max_right ..
  simp only [FitsBox,sum]
  by_cases z : v=0
  · have h₁ : wide k<u → a=c := fun h => (p.2 h).1
    have h₂ : wide k<w → b=d := fun h => (r.2 h).2
    have i := p.1
    have j := r.1
    clear p q r sum
    omega
  have a₁ : min b x≠min d y := by clear p q r sum;unfold v at z;omega
  have a₂ : max a x≠max c y := by clear p q r sum;unfold v at z;omega
  have a₃ : max a x=c → u=0 := by clear p q r sum a₁ a₂ z;unfold u;omega
  have a₄ : b=min d y → w=0 := by clear p q r sum a₁ a₂ a₃ z;unfold w;omega
  have i : u≤wide k := Nat.le_of_not_lt fun z => a₁ (p.2 z).2
  have j : w≤wide k := Nat.le_of_not_lt fun z => a₂ (r.2 z).1
  have b : wide k<v → u=0 ∧ w=0 := fun z => ⟨a₃ (q.2 z).1,a₄ (q.2 z).2⟩
  have f := q.1
  clear p q r sum a₁ a₂ a₃ a₄
  omega

#print axioms addCuts
#print axioms stepSize
#print axioms pack
end HistoryDifferent
end Envelope

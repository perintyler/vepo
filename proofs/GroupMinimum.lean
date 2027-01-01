import GroupDense
namespace Envelope
namespace GroupCache
open HistoryGroupPanel HistoryStarPanel Cache.Numbering Cache.Recode Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n m : Nat} {ts : List (List (Event X E))} {v : X → Nat} {eq : X → X → Bool}
  {x y : X} {g : Menu n m}

def build (ts : List (List (Event X E))) (eq : X → X → Bool) (n m : Nat) (v : X → Nat) :=
  design n m (lookup ts eq n v)

theorem assignedPair (a : Numbering.Exact ts f eq) (c : Compatible ts f n v)
    (b : diversity ts f ≤ 2^m) (p : x∈entries ts) (q : y∈entries ts) :
    key v (build ts eq n m v) y=key v (build ts eq n m v) x ↔
      number ts eq y=number ts eq x := by
  have bound (z) (u : z∈entries ts) : lookup ts eq n v (site n (v z)) < 2^m := by
    rw [assigned a c u]
    exact Nat.lt_of_lt_of_le (small a u) b
  rw [key,key,atSite _ (v y),atSite _ (v x),← HistoryGroupPanel.compare,build,
      realizes _ (bounded _ _) (bounded _ _) (bound _ q) (bound _ p),
      assigned a c q,assigned a c p,equal q p]

theorem achieves (a : Numbering.Exact ts f eq) (c : Compatible ts f n v)
    (b : diversity ts f ≤ 2^m) :
    Faithful (corpus ts) f (key v (build ts eq n m v)) := by
  have t (z) (u : Demand (corpus ts) z) (w) (h : Acquired (corpus ts) w) :=
    (assignedPair a c b (included (hit.mpr u)) (got.mpr h)).trans
      (sameNumber a (hit.mpr u) (got.mpr h))
  exact ⟨fun _ p _ q => (t _ p _ q).mpr,fun _ p _ q => (t _ p _ q).mp⟩

theorem law (ts : List (List (Event X E))) (f : X → K) (n m : Nat) (v : X → Nat) :
    (∃ g : Menu n m, Faithful (corpus ts) f (key v g)) ↔
    Compatible ts f n v ∧ diversity ts f ≤ 2^m := by
  classical
  refine ⟨fun ⟨_,a⟩ => required a,fun ⟨c,b⟩ => ?_⟩
  have a : Numbering.Exact ts f (fun x y => decide (f y=f x)) :=
    fun _ _ _ _ => decide_eq_true_iff
  exact ⟨_,achieves a c b⟩

#print axioms assignedPair
#print axioms achieves
#print axioms law
end GroupCache
end Envelope

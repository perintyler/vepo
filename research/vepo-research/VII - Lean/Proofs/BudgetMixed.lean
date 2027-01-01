import BudgetRows
namespace Cache
namespace BudgetCompare
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.BudgetRange
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {A B D : Type} [DecidableEq K] [DecidableEq A] [DecidableEq B]
  {g : List (Arc A K E)} {h : List (Arc B K D)} {i : List A} {j : List B}
  {lo hi d : K → Nat} {m : Nat} {c : Cap K} {w v : List K}

def mixed (lo hi : K → Nat) (w : List K) (k : K) :=
  if k∈w then hi k else lo k

theorem asTip : mixed lo hi w = tip lo hi w := by
  funext k
  by_cases z : k∈w <;> simp [mixed,tip,z]

def tests (g : List (Arc A K E)) (h : List (Arc B K D)) (m : Nat) (lo hi : K → Nat) :=
  minimum g m lo :: (rows h).map (fun w => minimum g m (mixed lo hi w))

theorem count :
    (tests g h m lo hi).length=(sources h).length+1 := by
  simp [tests,rows]

theorem admitted (a : ∀ k, lo k≤hi k) (u : c∈tests g h m lo hi) :
    Admits m lo hi c := by
  have l : Inside lo hi lo := fun k => ⟨Nat.le_refl _,a k⟩
  rcases List.mem_cons.mp u with rfl|p
  · exact ⟨Nat.le_max_left _ _,l⟩
  obtain ⟨w,_,rfl⟩ := List.mem_map.mp p
  rw [asTip]
  exact ⟨Nat.le_max_left _ _,insideTip l w⟩

theorem cost (a : w.Nodup) (z : Admits m lo hi c) (u : Holding.check g i c=true)
    (q : mass (tip lo hi w) w ≤ (minimum g m (tip lo hi w)).bytes) :
    mass c.weight w ≤ c.bytes := by
  apply Nat.le_of_not_gt
  intro y
  have l : c.bytes < mass (tip lo hi w) w := by
    rw [BudgetRange.high]
    exact Nat.lt_of_lt_of_le y (monotone (fun k _ => (z.2 k).2))
  have p : peak (rows g) (mass (tip lo hi w)) ≤ mass (tip lo hi w) w-1 := by
    apply peakLaw.mpr
    intro v r
    have x : mass (tip lo hi w) v < mass (tip lo hi w) w := by
      apply Nat.lt_of_not_ge
      intro b
      have s := every (nodup r) a ((corner (nodup r) a).mp b) z.2
      exact (Nat.not_le.mpr y) (Nat.le_trans s ((checkRows.mp u).2 v r).2.2)
    omega
  change _ ≤ max m (peak (rows g) (mass (tip lo hi w))) at q
  have := z.1
  omega

#print axioms asTip
#print axioms count
#print axioms admitted
#print axioms cost
end BudgetCompare
end Cache

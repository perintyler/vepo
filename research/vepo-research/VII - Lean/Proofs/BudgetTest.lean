import CompilePreview
namespace Cache
namespace BudgetOrder
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {A B D : Type} {R : Moves A K E} {T : Moves B K D}
  {i : A → Prop} {j : B → Prop} {c : Cap K} {w v : List K}

def Can (R : Moves A K E) (i : A → Prop) (c : Cap K) :=
  ∃ u, Implements R i c u

def Transfers (R : Moves A K E) (i : A → Prop) (T : Moves B K D) (j : B → Prop) :=
  ∀ c, Can R i c → Can T j c

def Contains (R : Moves A K E) (T : Moves B K D) :=
  ∀ t, (∀ k, ¬Forced T t k) ∨ ∃ s, ∀ k, Forced T t k → Forced R s k

def Simple (c : Cap K) := ∀ k, c.weight k ≤ 1

open Classical in
noncomputable def probe (n : Nat) (w : List K) : Cap K :=
  ⟨n,w.length-1,fun k => if k∈w then 1 else 0⟩

theorem simple (n : Nat) (w : List K) : Simple (probe n w) := by
  intro k
  simp [probe]
  split <;> decide

open Classical in
theorem weight (n : Nat) (w v : List K) :
    (v.map (probe n w).weight).sum=(v.filter fun k => decide (k∈w)).length := by
  induction v with
  | nil => simp
  | cons k v ih =>
    rw [List.map_cons,List.sum_cons,ih]
    by_cases h : k∈w <;> simp [probe,h,Nat.add_comm]

theorem excludes {n : Nat} (h : w≠[]) : ¬ Fits (probe n w) w := by
  classical
  intro a
  have b := a.2.2
  rw [weight,List.filter_eq_self.mpr (by simp)] at b
  change w.length ≤ w.length-1 at b
  cases w <;> simp_all <;> omega

theorem includes {n : Nat} (b : v.Nodup) (r : v.length ≤ n) (m : ¬w⊆v) :
    Fits (probe n w) v := by
  classical
  refine ⟨b,r,?_⟩
  rw [weight]
  let u := w.filter (fun k => decide (k∈v))
  have z : (v.filter fun k => decide (k∈w)) ⊆ u := by
    intro k a
    simpa [u,and_comm] using a
  have l := List.Nodup.length_le_of_subset (b.filter _) z
  have x : u.length<w.length := by
    apply Nat.lt_of_not_ge
    intro g
    have eq : u=w := List.Sublist.eq_of_length_le List.filter_sublist g
    exact m (fun k a => of_decide_eq_true ((List.filter_eq_self.mp eq) k a))
  change _ ≤ w.length-1
  omega

#print axioms simple
#print axioms weight
#print axioms excludes
#print axioms includes
end BudgetOrder
end Cache

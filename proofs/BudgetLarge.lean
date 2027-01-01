import BudgetSingleton
namespace Cache
namespace BudgetOrder
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {A B D : Type} {R : Moves A K E} {T : Moves B K D}
  {i : A → Prop} {j : B → Prop} {c : Cap K} {w v : List K}
variable {m b : Nat}

def Slots (m : Nat) (R : Moves A K E) (i : A → Prop) (T : Moves B K D) (j : B → Prop) :=
  ∀ n, Can R i ⟨n,m,fun _ => 0⟩ → Can T j ⟨n,m,fun _ => 0⟩

def Large (m b : Nat) (R : Moves A K E) (T : Moves B K D) :=
  ∀ t w, List.Nodup w → (∀ k∈w, Forced T t k) → m < b*w.length →
    ∃ s, ∀ k∈w, Forced R s k

theorem zero (m : Nat) (a : Can R i c) :
    Can R i ⟨c.entries,m,fun _ => 0⟩ := by
  obtain ⟨u,h,b,d⟩ := free a
  exact ⟨u,h,fun s => ⟨(b s).1,(b s).2.1,Nat.le_trans (b s).2.2 (Nat.zero_le _)⟩,d⟩

theorem costs (v : List K) (h : ∀ k, c.weight k ≤ b) :
    (v.map c.weight).sum ≤ b*v.length := by
  induction v with
  | nil => simp
  | cons k v ih =>
    rw [List.map_cons,List.sum_cons,List.length_cons,Nat.mul_succ]
    have := h k
    omega

theorem coverLarge (a : Can R i c) (h : Bounded m b R i T j) : Large m b R T := by
  classical
  intro t w nd inT hi
  cases b with
  | zero => simp at hi
  | succ r =>
    have z : w≠[] := by rintro rfl; simp at hi
    have floorOk : m ≤ (raise r (probe c.entries w)).bytes := by
      change m ≤ (r+1)*(w.length-1)+r
      cases w with
      | nil => contradiction
      | cons k w =>
        rw [List.length_cons,Nat.add_sub_cancel]
        rw [List.length_cons,Nat.mul_succ] at hi
        omega
    have wt : ∀ k, (raise r (probe c.entries w)).weight k ≤ r+1 := by
      intro k
      simp [raise,probe]
      split <;> simp
    apply Classical.byContradiction
    intro no
    obtain ⟨clean,cold,fund⟩ := Obligation.law.mp a
    have ok : Can R i (probe c.entries w) := by
      refine Obligation.law.mpr ⟨clean,cold,?_⟩
      intro s
      have v := Obligation.fits fund s
      refine ⟨least fund s,includes v.1 v.2.1 ?_,fun _ => (Obligation.mem fund).mpr⟩
      intro sub
      exact no ⟨s,fun _ l => (Obligation.mem fund).mp (sub l)⟩
    obtain ⟨u,d⟩ := (same r).mp (h _ floorOk wt ((same r).mpr ok))
    exact excludes z (shrink (d.2.1 t) nd (fun _ l => must d (inT _ l)))

#print axioms zero
#print axioms costs
#print axioms coverLarge
end BudgetOrder
end Cache

import ForkValue
namespace Envelope
namespace Competition
open Prefix MaxKey Copies Residual
variable {H : Row} {I : Nat → Prop} {u v w z : Word} {i j m n B : Nat}

namespace Tie
def table : Row := fun x c n => x<3 ∧ (c=0 ∧ n=x ∨ c=1 ∧ x<2 ∧ n=0)
def seen (x : Nat) := x<3
def high : Word := [1,1]
def low : Word := [0,0]

theorem zeroOne (f : Common table w 1) : cost table w 1 = 0 := by
  induction w with
  | nil => rfl
  | cons x w ih =>
    obtain ⟨_,a⟩ := f x (by simp)
    have d : dist table x 1 = 0 :=
      distIs (by unfold table at *;omega) (fun _ _ => Nat.zero_le _)
    change dist table x 1 + cost table w 1 = 0
    rw [d,ih (fun _ m => f _ (List.mem_cons_of_mem _ m))]

theorem costs : cost table high 0 = 2 ∧ ∀ i, cost table low i = 0 := by
  have x : dist table 1 0 = 1 :=
    distIs (by simp [table]) (by unfold table;intros;omega)
  refine ⟨by simp [high,cost,x],fun i => ?_⟩
  have y : dist table 0 i = 0 := by
    by_cases h : Reach table 0 i
    · obtain ⟨_,z|z⟩ := (shortest h).1
      · exact z.2
      exact z.2.2
    simp [dist,h]
  simp [low,cost,y]

theorem boundID (l : 2 ≤ w.length) (t : Common table w i) : i=0 ∨ i=1 := by
  obtain ⟨x,m⟩ := List.exists_mem_of_ne_nil w (by intro e;subst w;simp at l)
  obtain ⟨_,a⟩ := t x m
  unfold table at a
  omega

theorem highWins (t : Common table (high++w) 1) : Picks table (high++w) 1 := by
  have l : 2 ≤ (high++w).length := by simp [high]
  refine (pick l).mpr ⟨t,fun i h => ?_⟩
  rcases boundID l h with rfl|rfl
  · rw [zeroOne t,added,costs.1]
    left;omega
  exact .inr ⟨rfl,Nat.le_refl _⟩

theorem sameLive (i : Nat) : Live table seen high i ↔ Live table seen low i := by
  have top : Common table (high++[]) 1 := by simp [high,Common,Reach,table]
  have ones : Common table (low++high) 1 := by simp [high,low,Common,Reach,table]
  have one : Picks table (low++high) 1 :=
    (permPick List.perm_append_comm).mp (highWins ((join.mpr ⟨(join.mp ones).2,(join.mp ones).1⟩)))
  have zero : Picks table (high++[2]) 0 := by
    apply (pick (by decide)).mpr
    refine ⟨by simp [high,Common,Reach,table],fun j f => ?_⟩
    obtain ⟨_,a⟩ := f 2 (by simp)
    have : j=0 := by unfold table at a;omega
    subst j
    exact .inr ⟨rfl,Nat.le_refl _⟩
  have bothZero : Picks table (low++[]) 0 := by
    rw [List.append_nil]
    refine (pick (by decide)).mpr ⟨by simp [low,Common,Reach,table],fun j _ => ?_⟩
    exact .inr ⟨by rw [costs.2,costs.2],Nat.zero_le _⟩
  constructor
  · rintro ⟨w,o,p⟩
    rcases boundID p.1 ((pick p.1).mp p).1 with rfl|rfl
    · exact ⟨[],by simp [Over],bothZero⟩
    exact ⟨high,by simp [Over,seen,high],one⟩
  rintro ⟨w,o,p⟩
  rcases boundID p.1 ((pick p.1).mp p).1 with rfl|rfl
  · exact ⟨[2],by simp [Over,seen],zero⟩
  exact ⟨[],by simp [Over],highWins top⟩

#print axioms sameLive
end Tie
end Competition
end Envelope

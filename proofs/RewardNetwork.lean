import RewardReduction
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace PairwiseCost
open Unary Alternating
variable {vs : List Nat} {f : Energy} {i j : Nat} {x y : Bits} {ss : List Site}

variable {D : SetList} {v s : Bits}

namespace Triples
variable {k n : Nat} {us : List Nat} {g : Energy}

variable {es : Graph} {A B e : SetList}

namespace Rewards
open Adaptive
variable {ls : SetList} {c : Int}

def spokes (i : Nat) (e : SetList) : List Arc :=
  e.map fun j => ⟨.aux i,.var j,2⟩

def star (i : Nat) (e : SetList) : List Arc :=
  ⟨.fixed true,.aux i,2⟩::spokes i e

theorem off (x h : Bits) (u : h i=false) (e : SetList) : cost x h (spokes i e)=0 := by
  induction e with
  | nil => rfl
  | cons j e ih =>
    simp only [spokes,List.map_cons,cost,side,fee,u] at ih ⊢
    simp [ih]

theorem on (x h : Bits) (u : h i=true) (e : SetList) :
    0≤cost x h (spokes i e) ∧
    (if e.all x then cost x h (spokes i e)=0 else 2≤cost x h (spokes i e)) := by
  induction e with
  | nil => exact ⟨Int.le_refl _,rfl⟩
  | cons j e ih =>
    simp only [spokes,List.map_cons,cost,side,fee,u,List.all_cons] at ih ⊢
    cases x j <;> cases p : e.all x <;> simp [p] at ih ⊢ <;> omega

theorem starLaw (x h : Bits) (i : Nat) (e : SetList) :
    miss e x≤cost x h (star i e) ∧ (h i=e.all x → cost x h (star i e)=miss e x) := by
  rw [star,cost,side,side,fee,miss]
  cases p : h i
  · rw [off x h p]
    cases e.all x <;> simp
  have m := on x h p e
  cases u : e.all x <;> simp [u] at m ⊢ <;> omega

def network : Graph → Nat → List Arc
  | [], _ => []
  | e::es, i => star i e ++ network es (i+1)

def select (x : Bits) : Graph → Nat → Bits
  | [], _ => fun _ => false
  | e::es, i => fun k => if k=i then e.all x else select x es (i+1) k

theorem appendCost (x h : Bits) (as bs : List Arc) :
    cost x h (as++bs)=cost x h as+cost x h bs := by
  induction as with
  | nil => simp [cost]
  | cons a as ih => rw [List.cons_append,cost,cost,ih,Int.add_assoc]

theorem networkLaw (x h : Bits) (es : Graph) (i : Nat) :
    penalty es x≤cost x h (network es i) ∧
    ((∀ k, i≤k → h k=select x es i k) → cost x h (network es i)=penalty es x) := by
  induction es generalizing i with
  | nil => exact ⟨Int.le_refl _,fun _ => rfl⟩
  | cons e es ih =>
    obtain ⟨a,b⟩ := starLaw x h i e
    obtain ⟨d,r⟩ := ih (i+1)
    simp only [network,appendCost,penalty]
    refine ⟨by omega,fun m => ?_⟩
    rw [b (by simpa [select] using m i (Nat.le_refl _)),r (fun k p => by
      simpa [select,show k≠i by omega] using m k (by omega))]

#print axioms networkLaw
end Rewards
end Triples
end PairwiseCost
end Residual
end Alignment
end CutModel

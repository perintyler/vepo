import RewardNeed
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

theorem down (e : SetList) : Submod (miss e) := by
  intro x y
  have b : e.all (lo x y)=true ↔ e.all x=true ∧ e.all y=true := by
    simp only [List.all_eq_true,lo,Bool.and_eq_true]
    exact ⟨fun h => ⟨fun i m => (h i m).1,fun i m => (h i m).2⟩,
      fun h i m => ⟨h.1 i m,h.2 i m⟩⟩
  have a : e.all x=true ∨ e.all y=true → e.all (hi x y)=true := by
    simp only [List.all_eq_true,hi,Bool.or_eq_true]
    rintro (q|q) i m
    · exact .inl (q i m)
    exact .inr (q i m)
  unfold miss
  split <;> split <;> split <;> split <;> grind

theorem subPin (q : Submod f) (D : SetList) (v : Bits) : Submod (residual f D v) := by
  intro x y
  have a : lo (force D v x) (force D v y)=force D v (lo x y) := by
    funext k;by_cases h : k∈D <;> simp [lo,force,h]
  have b : hi (force D v x) (force D v y)=force D v (hi x y) := by
    funext k;by_cases h : k∈D <;> simp [hi,force,h]
  have r := q (force D v x) (force D v y)
  rw [a,b] at r
  exact r

theorem enough (h : Good es D v) : Sharp.Easy (residual (penalty es) D v) := by
  induction es with
  | nil => exact Sharp.constant 0
  | cons e es ih =>
    refine Sharp.plus (f:=residual (miss e) D v) ?_
      (ih (fun d m => h d (List.mem_cons_of_mem _ m)))
    by_cases a : LitUp e D v
    · have s : Supported e (miss e) := fun _ _ p => agree p
      exact ⟨(SupportGap.fewWorks s (h _ List.mem_cons_self a) v).1,subPin (down e) D v⟩
    rw [dark a]
    exact Sharp.constant _

theorem readyLaw : Ready (residual (priceOf c es) D v) ↔ Good es D v :=
  ⟨fun h => required h.1,fun h => Sharp.ready (Sharp.plus (Sharp.constant c) (enough h))⟩

theorem fileLaw :
    Ready (residual (energy (goal es) (sites es)) D v) ↔ Good es D v := by
  rw [transfer]
  exact readyLaw

#print axioms fileLaw
end Rewards
end Triples
end PairwiseCost
end Residual
end Alignment
end CutModel

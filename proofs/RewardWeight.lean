import RewardTrim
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

def factor (e : SetList) := max 1 (e.length-1)

def weight : Graph → Nat
  | [] => 1
  | e::es => factor e*weight es

theorem positive (es : Graph) : 0<weight es := by
  induction es with
  | nil => exact Nat.zero_lt_one
  | cons e es ih => exact Nat.mul_pos (by unfold factor;omega) ih

def Live (es : Graph) (i : Nat) := ∃ e∈es, i∈e ∧ 2<e.length

theorem division (d : es.flatten.Nodup) (i : Nat) :
    weight es≤weight (trim i false es)+weight (trim i true es) ∧
    (Live es i → weight es=weight (trim i false es)+weight (trim i true es)) := by
  induction es with
  | nil => exact ⟨by simp [weight,trim],by simp [Live]⟩
  | cons e es ih =>
    rw [List.flatten_cons,List.nodup_append] at d
    by_cases m : i∈e
    · have z : i∉es.flatten := fun p => d.2.2 _ m _ p rfl
      simp only [trim,m,ite_true,Bool.false_eq_true,ite_false,weight,
        (untouched z true).1,(untouched z false).1]
      rw [Nat.add_comm (weight es),← Nat.succ_mul]
      have r := List.length_erase_of_mem m
      refine ⟨Nat.mul_le_mul_right _ (by unfold factor;omega),?_⟩
      rintro ⟨a,b,c,h⟩
      rcases List.mem_cons.mp b with rfl|p
      · congr 1;unfold factor;omega
      exact (z (List.mem_flatten.mpr ⟨_,p,c⟩)).elim
    simp only [trim,m,ite_false,weight,← Nat.mul_add]
    obtain ⟨l,r⟩ := ih d.2.1
    refine ⟨Nat.mul_le_mul_left _ l,fun h => ?_⟩
    obtain ⟨a,b,c,u⟩ := h
    rw [r ⟨a,(List.mem_cons.mp b).resolve_left (by rintro rfl;contradiction),c,u⟩]

theorem atLeaf (d : es.flatten.Nodup) (q : Ready (priceOf c es)) : weight es=1 := by
  have h := onesLaw.mp (readyLaw.mp (closed q [] ones))
  clear q
  induction es with
  | nil => rfl
  | cons e es ih =>
    rw [List.flatten_cons,List.nodup_append] at d
    have u := SupportGap.fewBound d.1 (h e List.mem_cons_self)
    rw [List.length_nil] at u
    rw [weight,ih d.2.1 (fun l m => h l (List.mem_cons_of_mem _ m)),Nat.mul_one]
    unfold factor;omega

#print axioms division
end Rewards
end Triples
end PairwiseCost
end Residual
end Alignment
end CutModel

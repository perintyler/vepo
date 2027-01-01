import RewardBudget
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

def Uniform (es : Graph) := ∀ e∈es, e.Nodup ∧ e.length=3

theorem three (h : e.Nodup) (b : e.length=3) :
    SupportGap.Few e D ↔ ∃ i∈e, i∈D := by
  match e with
  | [i,j,k] =>
    simp only [List.nodup_cons,List.mem_cons,List.not_mem_nil,or_false,not_or] at h
    constructor
    · rintro ⟨p,q,w⟩
      by_cases a : i∈D
      · exact ⟨_,by simp,a⟩
      by_cases c : j∈D
      · exact ⟨_,by simp,c⟩
      have u := w (a:=i) (by simp)
      have v := w (a:=j) (by simp)
      have r := w (a:=k) (by simp)
      refine ⟨k,by simp,?_⟩
      simp only [List.mem_cons] at u v r
      grind
    rintro ⟨d,m,z⟩
    simp at m
    rcases m with rfl|rfl|rfl
    · exact ⟨j,k,by simp [List.cons_subset,z]⟩
    · exact ⟨i,k,by simp [List.cons_subset,z]⟩
    exact ⟨i,j,by simp [List.cons_subset,z]⟩
  | [] | [_] | [_,_] | _::_::_::_::_ => simp at b

theorem uniformCover (h : Uniform es) : Cover es D ↔ Covers es D :=
  ⟨fun a e m => (three (h e m).1 (h e m).2).mp (a e m),
   fun a e m => (three (h e m).1 (h e m).2).mpr (a e m)⟩

theorem reduction (h : Uniform es) :
    Adaptive.Within (energy (goal es) (sites es)) us n ↔
      ∃ D, D⊆us ∧ D.Nodup ∧ D.length≤n ∧ Covers es D := by
  simp only [attain,uniformCover h]

theorem linear (h : Uniform es) (x : Bits) :
    (goal es).length=6*es.length ∧ (render (sites es) x).length=9*es.length := by
  have z : es.flatten.length=3*es.length ∧ volume es=12*es.length := by
    induction es with
    | nil => exact ⟨rfl,rfl⟩
    | cons e es ih =>
      have := ih (fun d m => h d (List.mem_cons_of_mem _ m))
      have m := (h e List.mem_cons_self).2
      simp only [List.flatten_cons,List.length_append,List.length_cons,volume,
        List.map_cons,List.sum_cons,m] at this ⊢
      omega
  have := sizes es x
  omega

#print axioms reduction
#print axioms linear
end Rewards
end Triples
end PairwiseCost
end Residual
end Alignment
end CutModel

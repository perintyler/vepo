import RewardCut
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

def trim (i : Nat) (b : Bool) : Graph → Graph
  | [] => []
  | e::es => if i∈e then
      if b then e.erase i :: trim i b es else trim i b es
    else e::trim i b es

def offset (i : Nat) (b : Bool) : Graph → Int
  | [] => 0
  | e::es => (if i∈e ∧ b=false then 2 else 0)+offset i b es

theorem untouched (h : i∉es.flatten) (b : Bool) :
    trim i b es=es ∧ offset i b es=0 := by
  induction es with
  | nil => exact ⟨rfl,rfl⟩
  | cons e es ih =>
    rw [List.flatten_cons,List.mem_append,not_or] at h
    simp [trim,offset,h.1,(ih h.2).1,(ih h.2).2]

theorem residualGroups (es : Graph) (i : Nat) (b : Bool) :
    (trim i b es).flatten.Sublist es.flatten := by
  induction es with
  | nil => exact List.Sublist.refl _
  | cons e es ih =>
    rw [trim,List.flatten_cons]
    split
    · split
      · rw [List.flatten_cons]
        exact List.erase_sublist.append ih
      exact ih.trans (List.sublist_append_right ..)
    rw [List.flatten_cons]
    exact (List.Sublist.refl _).append ih

theorem keep (d : e.Nodup) (i : Nat) (x : Bits) :
    miss e (setAt x i true)=miss (e.erase i) x := by
  have h : e.all (setAt x i true)= (e.erase i).all x := by
    apply Bool.eq_iff_iff.mpr
    simp only [List.all_eq_true,d.mem_erase_iff]
    constructor
    · rintro q j ⟨u,m⟩
      simpa [setAt,u] using q j m
    intro q j m
    by_cases w : j=i
    · simp [setAt,w]
    simp [setAt,w,q j ⟨w,m⟩]
  rw [miss,miss,h]

theorem trimCost (d : es.flatten.Nodup) (x : Bits) (i : Nat) (b : Bool) :
    penalty es (setAt x i b)=offset i b es+penalty (trim i b es) x := by
  induction es with
  | nil => rfl
  | cons e es ih =>
    rw [List.flatten_cons,List.nodup_append] at d
    specialize ih d.2.1
    by_cases m : i∈e
    · cases b
      · simp only [penalty,trim,offset,m,ite_true,Bool.false_eq_true,ite_false,and_self]
        rw [unlit m (by simp [setAt])]
        omega
      simp [penalty,trim,offset,m,keep d.1,ih]
      omega
    have q : miss e (setAt x i b)=miss e x :=
      agree (fun k r => by simp [setAt,show k≠i by rintro rfl;contradiction])
    simp [trim,penalty,offset,m,q,ih]
    omega

theorem trimLaw (d : es.flatten.Nodup) (c : Int) (i : Nat) (b : Bool) :
    fix i b (priceOf c es)=priceOf (c+offset i b es) (trim i b es) := by
  funext x;rw [fix,priceOf,priceOf,trimCost d,Int.add_assoc]

#print axioms trimLaw
end Rewards
end Triples
end PairwiseCost
end Residual
end Alignment
end CutModel

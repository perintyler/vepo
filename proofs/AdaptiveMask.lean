import AdaptiveFamily
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace PairwiseCost
open Unary Alternating
variable {vs : List Nat} {f : Energy} {i j : Nat} {x y : Bits} {ss : List Site}

variable {D : SetList} {v s : Bits}

namespace Adaptive

namespace SupportGap
open Sharp
variable {us : List Nat} {p : Plan} {n k : Nat} {g : Energy}

def mask (ls : List Nat) (v : Bits) (f : Energy) : Energy := fun x =>
  if ls.all (fun i => x i == v i) then f x else 0

theorem off {b : Bool} (ls : List Nat) (v : Bits) (f : Energy) (h : b≠v i) :
    fix i b (mask (i::ls) v f)=(fun _ => 0) := by
  funext x
  simp [fix,mask,setAt,h]

theorem on (ls : List Nat) (v : Bits) (f : Energy) (h : i∉ls) :
    fix i (v i) (mask (i::ls) v f)=mask ls v (fix i (v i) f) := by
  funext x
  have u : (∀ j∈ls, setAt x i (v i) j=v j) ↔ ∀ j∈ls, x j=v j := by
    have e (j) (m : j∈ls) : setAt x i (v i) j=x j := by
      simp [setAt,show j≠i by rintro rfl;contradiction]
    exact ⟨fun r j m => (e j m).symm.trans (r j m),fun r j m => (e j m).trans (r j m)⟩
  simp only [fix,mask,List.all_cons,Bool.and_eq_true,List.all_eq_true,beq_iff_eq,u]
  simp [setAt]

theorem withinQueries (p : Plan) (v : Bits) : route v p⊆queries p :=
  (routeLaw (easyStrong (constant 0) p |> valid)
    ((allowedLaw p).mpr (List.Subset.refl _)) v).1

theorem masked (a : Easy f) (q : (queries p).Nodup) (v : Bits) :
    Strong (mask (route v p) v f) p := by
  induction p generalizing f with
  | leaf =>
    have e : mask [] v f=f := by funext x;simp [mask]
    rw [route,e]
    exact a
  | ask i l r u w =>
    rw [queries,List.nodup_cons,List.nodup_append] at q
    rw [Strong,route]
    have z := on (i:=i) (route v l) v f (fun h =>
      q.1 (List.mem_append_left _ (withinQueries _ _ h)))
    have y := on (i:=i) (route v r) v f (fun h =>
      q.1 (List.mem_append_right _ (withinQueries _ _ h)))
    cases e : v i
    · rw [e] at z
      simp only [Bool.false_eq_true,ite_false,z,off _ _ _ (show true≠v i by simp [e])]
      exact ⟨u (pin a _ _) q.2.1,easyStrong (constant _) _⟩
    rw [e] at y
    simp only [ite_true,y,off _ _ _ (show false≠v i by simp [e])]
    exact ⟨easyStrong (constant _) _,w (pin a _ _) q.2.2.1⟩

#print axioms masked
end SupportGap
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel

import AdaptiveSimultaneous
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

def Strong (f : Energy) : Plan → Prop
  | .leaf => Easy f
  | .ask i l r => Strong (fix i false f) l ∧ Strong (fix i true f) r

theorem valid (h : Strong f p) : Valid f p := by
  induction p generalizing f with
  | leaf => exact Sharp.ready h
  | ask _ _ _ a b => exact ⟨a h.1,b h.2⟩

theorem easyStrong (a : Easy f) (p : Plan) : Strong f p := by
  induction p generalizing f with
  | leaf => exact a
  | ask i l r u w => exact ⟨u (pin a i false),w (pin a i true)⟩

theorem strongAdd (a : Strong f p) (b : Strong g p) : Strong (fun x => f x+g x) p := by
  induction p generalizing f g with
  | leaf => exact plus a b
  | ask _ _ _ u w => exact ⟨u a.1 b.1,w a.2 b.2⟩

def Family (vs : List Nat) (p : Plan) (f : Energy) := Supported vs f ∧ Strong f p

theorem familyAdd (a : Family vs p f) (b : Family vs p g) :
    Family vs p (fun x => f x+g x) :=
  ⟨fun x y e => by dsimp only;rw [a.1 x y e,b.1 x y e],strongAdd a.2 b.2⟩

theorem flatFamily (vs : List Nat) (p : Plan) (c : Int) :
    Family vs p (fun _ => c) := ⟨fun _ _ _ => rfl,easyStrong (constant c) p⟩

def change (v : Bits) (i j k : Nat) : Test where
  eval := fun f => mixed f j k v-mixed f j k (setAt v i (!v i))
  add := by intros; simp only [mixed];omega

theorem specializeTest (a : Pairwise (residual f D v))
    (e : i∉D) (b : j∉D) (c : k∉D) : (change v i j k).eval f=0 := by
  have u := baseDiff a v (setAt v i (!v i)) j k
  have m : force D v v=v := by funext l;simp [force]
  have n : force D v (setAt v i (!v i))=setAt v i (!v i) := by
    funext l
    by_cases h : l=i <;> simp [force,setAt,h,e]
  rw [intact b c,intact b c,m,n] at u
  simp [change,u]

#print axioms specializeTest
end SupportGap
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel

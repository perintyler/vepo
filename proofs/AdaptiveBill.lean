import AdaptiveEasy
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

namespace Sharp
variable {g : Energy} {k j' : Nat} {p : Plan} {c : Int}

def size (p : Plan) := (queries p).length

theorem fork (i : Nat) (l r : Plan) :
    size (.ask i l r)=size l+size r+1 := by simp [size,queries]

def bill : Plan → Nat → Energy
  | .leaf, _ => fun _ => 0
  | .ask _ l r, k => fun x =>
    surcharge (3*k+1) (3*k+2) (x (3*k)) x +
      (if x (3*k) then bill r (k+1+size l) x else bill l (k+1) x)

def label : Plan → Nat → Plan
  | .leaf, _ => .leaf
  | .ask _ l r, k => .ask (3*k) (label l (k+1)) (label r (k+1+size l))

theorem labelLaw (p : Plan) (k : Nat) :
    depth (label p k)=depth p ∧ size (label p k)=size p := by
  induction p generalizing k with
  | leaf => exact ⟨rfl,rfl⟩
  | ask i l r a b =>
    rw [label,depth,depth,fork,fork,(a _).1,(a _).2,(b _).1,(b _).2]
    exact ⟨rfl,rfl⟩

theorem localBill (p : Plan) (k : Nat)
    (h : ∀ i, 3*k≤i → i<3*(k+size p) → x i=y i) : bill p k x=bill p k y := by
  induction p generalizing k with
  | leaf => rfl
  | ask i l r a b =>
    rw [fork] at h
    simp only [bill]
    rw [a _ (by intros;apply h <;> omega),b _ (by intros;apply h <;> omega)]
    simp only [surcharge,h (3*k) (by omega) (by omega),h (3*k+1) (by omega) (by omega),
      h (3*k+2) (by omega) (by omega)]

theorem unchanged (p : Plan) (q : i<3*k) (b : Bool) (x : Bits) :
    bill p k (setAt x i b)=bill p k x := by
  apply localBill
  intro j m _
  simp [setAt,show j≠i by omega]

def fee (k : Nat) (b : Bool) := surcharge (3*k+1) (3*k+2) b

theorem step (g : Energy) (k i : Nat) (l r : Plan) (b : Bool) :
    fix (3*k) b (fun x => g x+bill (.ask i l r) k x) =
      fun x => (fix (3*k) b g x+fee k b x) +
        (if b then bill r (k+1+size l) x else bill l (k+1) x) := by
  funext x
  simp only [fix,bill]
  rw [unchanged r (by omega),unchanged l (by omega)]
  simp [setAt,fee,surcharge,Int.add_assoc]

theorem validLabel (p : Plan) (k : Nat) (a : Easy g) :
    Valid (fun x => g x+bill p k x) (label p k) := by
  induction p generalizing k g with
  | leaf => simpa [bill,label,Valid] using ready a
  | ask i l r u v =>
    rw [label,Valid,step,step]
    exact ⟨u _ (plus (pin a _ _) (negativePair ..)),v _ (plus (pin a _ _) (negativePair ..))⟩

#print axioms validLabel
end Sharp
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel

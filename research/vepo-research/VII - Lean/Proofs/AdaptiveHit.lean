import AdaptiveBill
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

theorem baseDiff (p : Pairwise g) (x y : Bits) (i j : Nat) :
    mixed g i j x=mixed g i j y := by
  obtain ⟨fs,rfl⟩ := p
  have h := staticPrice fs [i,j] i (by simp) j (by simp)
  exact (h x).trans (h y).symm

theorem cornerBill (p : Plan) (d : k<j) (a b : Bool) (x : Bits) :
    bill p j (corner (3*k+1) (3*k+2) a b x)=bill p j x := by
  apply localBill
  intro i m _
  simp [corner,show i≠3*k+1 by omega,show i≠3*k+2 by omega]

theorem difference (g : Energy) (i k : Nat) (l r : Plan) (x : Bits) :
    mixed (fun y => g y+bill (.ask i l r) k y) (3*k+1) (3*k+2) x =
    mixed g (3*k+1) (3*k+2) x + (if x (3*k) then -2 else 0) := by
  simp only [mixed,bill,cornerBill r (show k<k+1+size l by omega),
    cornerBill l (show k<k+1 by omega)]
  cases h : x (3*k) <;> simp [corner,surcharge,h] <;> omega

theorem requiredHit (a : Pairwise g) (i k : Nat) (l r : Plan)
    (h : Ready (residual (fun x => g x+bill (.ask i l r) k x) D v)) :
    k∈D.map (· / 3) := by
  by_cases b : k∈D.map (· / 3)
  · exact b
  have q (i : Nat) (u : i/3=k) : i∉D := fun m => b (List.mem_map.mpr ⟨_,m,u⟩)
  have w := baseDiff h.1 base (fun _ => true) (3*k+1) (3*k+2)
  rw [intact (q _ (by omega)) (q _ (by omega)),intact (q _ (by omega)) (q _ (by omega)),
    difference,difference,baseDiff a (force D v base) (force D v (fun _ => true))] at w
  simp [force,q (3*k) (by omega),base] at w
  omega

theorem nextReady (h : Ready (residual f D v)) (i : Nat) :
    Ready (residual (fix i (v i) f) D v) := by
  rw [afterPin,setSelf]
  exact enlarge (fun _ m => List.mem_cons_of_mem _ m) h

#print axioms requiredHit
end Sharp
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel

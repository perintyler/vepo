import GuardLower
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
namespace Guarded
open Sharp SupportGap Triples.Rewards LeafCount
variable {us : List Nat} {p q : Plan} {n k d : Nat} {g : Energy}

def check (vs : List Nat) (f : Energy) : Plan → Bool
  | .leaf => (worlds vs).all (fun x => f x == f base)
  | .ask i l r => check vs (fix i false f) l && check vs (fix i true f) r

theorem fixedSupport (h : Supported vs f) (i : Nat) (b : Bool) :
    Supported vs (fix i b f) := by
  intro x y a
  exact h _ _ (fun j m => by simp [setAt,a j m])

theorem checked (h : Supported vs f) (a : check vs f p=true) : Computes f p := by
  induction p generalizing f with
  | leaf =>
    have z (x : Bits) : f x=f base := by
      obtain ⟨v,m,u⟩ := coversPins vs x
      rw [h x v u]
      exact beq_iff_eq.mp (List.all_eq_true.mp a v m)
    exact fun x y => (z x).trans (z y).symm
  | ask i l r u w =>
    rw [check,Bool.and_eq_true] at a
    exact ⟨u (fixedSupport h _ _) a.1,w (fixedSupport h _ _) a.2⟩

def idx (x : Bits) := (x 0).toNat+2*(x 1).toNat+4*(x 2).toNat+
    8*(x 3).toNat+16*(x 4).toNat

def table : Energy := fun x => output truth (idx x)

theorem small : Supported (List.range 5) table := by
  intro x y a
  simp [table,idx,a 0 (by decide),a 1 (by decide),a 2 (by decide),a 3 (by decide),a 4 (by decide)]

theorem inputLaw : Agrees truth 4294967295 table := by
  have e : ∀ x : Fin 32, table (sample x.val)=output truth x.val := by decide +kernel
  intro x h
  have b : x<32 := by
    apply Classical.byContradiction
    intro q
    have z := Nat.pow_le_pow_right (n:=2) (by decide) (show 32≤x by omega)
    rw [Nat.testBit_lt_two_pow (by omega)] at h
    contradiction
  exact e ⟨x,b⟩

def fast : Plan := (.ask 0 (.ask 3 (.ask 2 (.ask 4 Plan.leaf Plan.leaf) Plan.leaf) (.ask 4 Plan.leaf Plan.leaf)) (.ask 1 (.ask 3 (.ask 4 Plan.leaf Plan.leaf) Plan.leaf) (.ask 2 (.ask 4 Plan.leaf Plan.leaf) (.ask 3 Plan.leaf Plan.leaf))))
def thin : Plan := (.ask 3 (.ask 4 Plan.leaf (.ask 2 Plan.leaf (.ask 0 Plan.leaf (.ask 1 Plan.leaf Plan.leaf)))) (.ask 0 (.ask 4 Plan.leaf Plan.leaf) (.ask 1 Plan.leaf (.ask 2 (.ask 4 Plan.leaf Plan.leaf) Plan.leaf))))

theorem upper : Possible table 4 12 ∧ Possible table 5 11 :=
  ⟨⟨fast,checked small (by decide +kernel),by decide,by decide⟩,
   ⟨thin,checked small (by decide +kernel),by decide,by decide⟩⟩

#print axioms upper
end Guarded
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel

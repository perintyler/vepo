import AdaptiveLower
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

theorem boundedShape (d n : Nat) (b : n<2^d) : ∃ p, depth p≤d ∧ size p=n := by
  induction d generalizing n with
  | zero =>
    have e : n=0 := by simp at b;omega
    exact ⟨.leaf,Nat.le_refl _,e.symm⟩
  | succ d ih =>
    cases n with
    | zero => exact ⟨.leaf,Nat.zero_le _,rfl⟩
    | succ n =>
      rw [Nat.pow_succ] at b
      obtain ⟨l,h,q⟩ := ih (n/2) (by omega)
      obtain ⟨r,m,w⟩ := ih (n-n/2) (by omega)
      exact ⟨.ask 0 l r,by rw [depth];omega,by rw [fork];omega⟩

theorem shape (d n : Nat) (a : d≤n) (b : n<2^d) : ∃ p, depth p=d ∧ size p=n := by
  induction d generalizing n with
  | zero =>
    obtain ⟨p,u,v⟩ := boundedShape 0 n b
    exact ⟨p,by omega,v⟩
  | succ d ih =>
    rw [Nat.pow_succ] at b
    have q := Nat.lt_two_pow_self (n:=d)
    let m := min (n-1) (2^d-1)
    obtain ⟨l,h,u⟩ := ih m (by unfold m;omega) (by unfold m;omega)
    obtain ⟨r,e,v⟩ := boundedShape d (n-1-m) (by unfold m;omega)
    exact ⟨.ask 0 l r,by rw [depth];omega,by rw [fork];unfold m at *;omega⟩

def Exact (f : Energy) (d n : Nat) :=
  (∃ us, Within f us d ∧ Fixed f us n) ∧
  (∀ us m, Within f us m → d≤m) ∧ ∀ D, All f D → n≤D.length

theorem exactBill (p : Plan) (k : Nat) (a : Easy g) :
    Exact (fun x => g x+bill p k x) (depth p) (size p) := by
  have valid := validLabel p k a
  have m := (allowedLaw (us:=queries (label p k)) _).mpr (List.Subset.refl _)
  obtain ⟨h,w⟩ := labelLaw p k
  refine ⟨⟨_,(withinLaw ..).mpr ⟨_,m,valid,Nat.le_of_eq h⟩,?_⟩,
    fun _ _ u => deep a u,fun _ z => mandatory a z⟩
  exact clean (List.Subset.refl _) (exhaustion valid m) (Nat.le_of_eq w)

theorem limits {d n : Nat} (q : Exact f d n) : d≤n ∧ n<2^d := by
  obtain ⟨⟨us,w,e⟩,u,z⟩ := q
  obtain ⟨D,_,_,m,h⟩ := exponential w
  have := z D h
  have := Nat.two_pow_pos d
  exact ⟨u us _ (fixedWithin e),by omega⟩

#print axioms exactBill
end Sharp
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel

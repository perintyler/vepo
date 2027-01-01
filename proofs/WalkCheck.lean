import NamedOnly
import Walks
namespace Envelope
namespace Pending
open Walks

def arcs (p : Parents) (x y : Nat) := y∈p x
variable {p : Parents} {N x y d n m k : Nat}

theorem enumerate (o : Ordered N p) (a : x<N) (b : x<k) :
    (y,n)∈walks p k x ↔ Walk (arcs p) x y n := by
  induction k generalizing x n with
  | zero => omega
  | succ k ih =>
    rw [walks,List.mem_cons,Prod.mk.injEq,List.mem_flatMap]
    constructor
    · rintro (⟨rfl,rfl⟩|⟨j,s,h⟩)
      · exact .stay _
      obtain ⟨⟨u,r⟩,l,w⟩ := List.mem_map.mp h
      simp only [Prod.mk.injEq] at w
      obtain ⟨rfl,rfl⟩ := w
      have := o x a j s
      exact .next s ((ih (by omega) (by omega)).mp l)
    · intro h
      cases h with
      | stay => exact .inl ⟨rfl,rfl⟩
      | @next _ j _ r s t =>
        have := o x a j s
        exact .inr ⟨j,s,List.mem_map.mpr ⟨(y,r),(ih (by omega) (by omega)).mpr t,rfl⟩⟩

theorem checkTwo (o : Ordered N p) (a : x<N) (b : y<N) :
    (d,n)∈pairs N p x y ↔ Sum (Walk (arcs p)) [x,y] d n := by
  rw [exactPairs o a b]
  simp only [Sum,← exactWalk (fuel:=N) o a a,← exactWalk (fuel:=N) o b b,
    ← enumerate (k:=N) o a a,← enumerate (k:=N) o b b]

def reaches (N : Nat) (p : Parents) (x y : Nat) :=
  (walks p N x).any fun z => z.1==y

theorem checkedReach (o : Ordered N p) (a : x<N) :
    reaches N p x y = true ↔ Reach (Walk (arcs p)) x y := by
  simp only [reaches,List.any_eq_true,beq_iff_eq,Reach]
  constructor
  · rintro ⟨⟨_,n⟩,m,rfl⟩
    exact ⟨_,(enumerate o a a).mp m⟩
  · rintro ⟨n,m⟩
    exact ⟨(y,n),(enumerate o a a).mpr m,rfl⟩

def wins (N : Nat) (p : Parents) (x y d : Nat) :=
  let ps := pairs N p x y
  ps.any fun u => u.1==d && ps.all fun v =>
    decide (u.2<v.2 ∨ (u.2=v.2 ∧ d≤v.1))

theorem checkedWin (o : Ordered N p) (a : x<N) (b : y<N) :
    wins N p x y d=true ↔ Picks (Walk (arcs p)) [x,y] d := by
  simp only [wins,List.any_eq_true,Bool.and_eq_true,beq_iff_eq,List.all_eq_true,
    decide_eq_true_eq]
  constructor
  · rintro ⟨⟨_,n⟩,u,rfl,h⟩
    exact ⟨by simp,n,(checkTwo o a b).mp u,
      fun z m w => h (z,m) ((checkTwo o a b).mpr w)⟩
  · rintro ⟨_,n,l,h⟩
    refine ⟨(d,n),(checkTwo o a b).mpr l,rfl,?_⟩
    rintro ⟨z,m⟩ w
    exact h z m ((checkTwo o a b).mp w)

def orderedB (N : Nat) (p : Parents) :=
  (List.range N).all fun x => (p x).all fun y => decide (y<x)

theorem checkedOrder (a : orderedB N p=true) : Ordered N p := by
  simpa [orderedB,List.all_eq_true,Ordered] using a

#print axioms checkedWin
end Pending
end Envelope

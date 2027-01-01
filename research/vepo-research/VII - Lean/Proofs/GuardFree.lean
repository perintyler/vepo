import GuardDetect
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

def spare (vs D : List Nat) := (D.filter (fun i => decide (i∉vs))).length

def Guards (vs : List Nat) (f g : Energy) :=
  Supported vs f ∧
  (∀ D v, Flat (residual f D v) → Ready (residual g D v)) ∧
  ∀ D v, Ready (residual g D v) → Flat (residual f D v) ∨ vs.length≤spare vs D

variable {gs : List Nat}

theorem twoFree (z : gs.Nodup) (h : gs.length=vs.length+1)
    (a : ∀ i∈gs, i∉vs) (q : spare vs D<vs.length) :
    ∃ i∈gs, ∃ j∈gs, i≠j ∧ i∉D ∧ j∉D := by
  let ds := D.filter (fun i => decide (i∉vs))
  have b (i : Nat) : ¬gs⊆i::ds := by
    intro u
    have := z.length_le_of_subset u
    rw [List.length_cons] at this
    change ds.length<vs.length at q
    omega
  have e (i) : ∃ j∈gs, i≠j ∧ j∉D := by
    apply Classical.byContradiction
    intro w
    apply b i
    intro j m
    by_cases r : i=j
    · simp [r]
    have s : j∈D := Classical.byContradiction (fun t => w ⟨j,m,r,t⟩)
    simp [ds,s,a j m]
  obtain ⟨i,m,_,u⟩ := e 0
  obtain ⟨j,t,d,v⟩ := e i
  exact ⟨i,m,j,t,d,u,v⟩

theorem guards (s : Supported vs f) (u : ∀ x, 0≤f x) (z : gs.Nodup)
    (h : gs.length=vs.length+1) (a : ∀ i∈gs, i∉vs) (c : Int) :
    Guards vs f (wrapped c f gs) := by
  refine ⟨s,fun _ _ b => release u b _ _,fun D v b => ?_⟩
  by_cases q : vs.length≤spare vs D
  · exact .inr q
  obtain ⟨i,m,j,w,e,l,r⟩ := twoFree z h a (by omega : spare vs D<vs.length)
  exact .inl (detect s a b.1 m w e l r)

#print axioms guards
end Guarded
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel

import GuardBudget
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

theorem flatLaw : Supported D f ↔ ∀ v, Flat (residual f D v) := by
  constructor
  · intro h v x y
    exact h _ _ (fun i m => by simp [force,m])
  intro h x y a
  have u : force D x x=x := by funext i;simp [force]
  have w : force D x y=y := by
    funext i;by_cases m : i∈D <;> simp [force,m,a]
  have z := h x x y
  rwa [residual,residual,u,w] at z

theorem spareBound (vs D : List Nat) : spare vs D≤D.length :=
  List.length_filter_le _ _

theorem short (h : Guards vs f g) (b : D.length<vs.length) :
    All g D ↔ Supported D f := by
  rw [flatLaw]
  have := spareBound vs D
  exact ⟨fun a v => (h.2.2 _ _ (a v)).resolve_right (by omega),
    fun a v => h.2.1 _ _ (a v)⟩

theorem fixedLaw (h : Guards vs f g) (q : vs⊆us) :
    Fixed g us n ↔ ∃ D, D⊆us ∧ D.length≤n ∧ Supported D f := by
  constructor
  · rintro ⟨D,b,_,e,w⟩
    by_cases a : vs.length≤n
    · exact ⟨vs,q,a,h.1⟩
    exact ⟨D,b,e,(short h (by omega)).mp w⟩
  rintro ⟨D,b,e,w⟩
  exact clean b (fun v => h.2.1 _ _ (flatLaw.mp w v)) e

theorem embed (s : Supported (List.range n) f) :
    ∃ t ss, ss.map Site.i⊆List.range (2*n+1) ∧ Guards (List.range n) f (energy t ss) := by
  let c := Alternating.lift (List.range n) f
  have a : Supported (List.range n) (fun x => f x+c) :=
    fun x y m => congrArg (fun k => k+c) (s x y m)
  have u (x : Bits) : 0≤f x+c := by
    have e := Alternating.enough (List.range n) f x
    rwa [s _ x (fun i m => by simp [project,m])] at e
  obtain ⟨t,ss,b,h⟩ := interval a u
  have z (D : SetList) (v : Bits) :
      Flat (residual (fun x => f x+c) D v) ↔ Flat (residual f D v) := by
    simp [Flat,residual]
  exact ⟨_,_,b,s,fun D v r => h.2.1 D v ((z D v).mpr r),
    fun D v r => (h.2.2 D v r).imp (z D v).mp id⟩

#print axioms embed
end Guarded
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel

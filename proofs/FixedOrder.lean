import FixedConflict
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

namespace Geometry
open Duel.Data
variable {ids : Word} {T U : Winners.Table}
namespace Fixed
variable {k : Nat}
variable {z : Nat}

def Reaches (F : Graph) (x y : Nat) := ∃ n, Route F x y n
open Classical in
noncomputable def height (B : Nat) (F : Graph) (y : Nat) :=
  ((List.range B).filter fun x => decide (Reaches F x y)).length

theorem forward (s : Reaches F x y) (t : Reaches F y z) : Reaches F x z := by
  obtain ⟨_,p⟩ := s
  obtain ⟨_,q⟩ := t
  exact ⟨_,append p q⟩

theorem earlier (a : Box I F B) (g : DAG F) (e : F x y) :
    height B F x < height B F y := by
  classical
  have d : Reaches F x y := ⟨_,.step e (.self _)⟩
  have p (i) : Reaches F i x → Reaches F i y := fun t => forward t d
  have eq : ((List.range B).filter fun i => decide (Reaches F i y)).filter
      (fun i => decide (Reaches F i x)) =
      (List.range B).filter (fun i => decide (Reaches F i x)) := by
    rw [List.filter_filter]
    apply List.filter_congr
    intro i _
    apply Bool.eq_iff_iff.mpr
    simp;exact p i
  unfold height
  rw [← eq]
  apply List.length_filter_lt_length_iff_exists.mpr
  refine ⟨y,List.mem_filter.mpr ⟨List.mem_range.mpr (a.2 _ _ e).2,
    decide_eq_true ⟨_,.self _⟩⟩,?_⟩
  intro t
  obtain ⟨_,q⟩ := of_decide_eq_true t
  have := g _ _ (.step e q)
  omega

theorem nondecreasing (a : Box I F B) (g : DAG F) (p : Route F x y n) :
    height B F x ≤ height B F y := by
  induction p with
  | self => exact Nat.le_refl _
  | step e _ ih => exact Nat.le_trans (Nat.le_of_lt (earlier a g e)) ih

def Aligned (B : Nat) (E F : Graph) (y : Nat) :=
  ∀ i j, height B F j < height B F y → (E i j ↔ F i j)

theorem liftEarlier (a : Box I F B) (g : DAG F) (s : Aligned B G F y)
    (r : height B F x < height B F y) (p : Route G z x n) :
    Route F z x n := by
  induction p with
  | self => exact .self _
  | step e _ ih =>
    have t := ih r
    exact .step ((s _ _ (Nat.lt_of_le_of_lt (nondecreasing a g t) r)).mp e) t

#print axioms liftEarlier
end Fixed
end Geometry
end Rewire
end Envelope

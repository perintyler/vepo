import FixedBuild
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

def released (ids : Word) (B : Nat) (T : Winners.Table) (n : Nat) :=
  (List.range B).filter (ready ids B T n)

theorem stable (ids : Word) (B : Nat) (T : Winners.Table) :
    ready ids B T B=ready ids B T (B+1) := by
  apply Classical.byContradiction
  intro bad
  have persistent (n) (l : n≤B) : ready ids B T n ≠ ready ids B T (n+1) := by
    intro e
    apply bad
    have propagate (k) (q : n≤k) : ready ids B T k=ready ids B T (k+1) := by
      induction q with
      | refl => exact e
      | step _ ih =>
        exact congrArg (fun f x => decide (x<B) && ids.all (fun i => prior ids B T f i x)) ih
    exact propagate B l
  have grow (n) (l : n≤B) : (released ids B T n).length < (released ids B T (n+1)).length := by
    have sub : (released ids B T (n+1)).filter (ready ids B T n)=released ids B T n := by
      unfold released
      rw [List.filter_filter]
      apply List.filter_congr
      intro i _
      apply Bool.eq_iff_iff.mpr
      simp
      exact fun t => later t (by omega)
    have ex : ∃ x, ready ids B T (n+1) x=true ∧ ¬ready ids B T n x=true := by
      apply Classical.byContradiction
      intro w
      apply persistent n l
      funext x
      apply Bool.eq_iff_iff.mpr
      exact ⟨fun t => later t (by omega),fun t => Classical.byContradiction fun u => w ⟨x,t,u⟩⟩
    obtain ⟨x,p,q⟩ := ex
    rw [← sub]
    exact List.length_filter_lt_length_iff_exists.mpr ⟨x,
      List.mem_filter.mpr ⟨List.mem_range.mpr (readyLaw.mp p).1,p⟩,q⟩
  have size (n) (l : n≤B+1) : n≤(released ids B T n).length := by
    induction n with
    | zero => exact Nat.zero_le _
    | succ n ih => exact Nat.lt_of_le_of_lt (ih (by omega)) (grow n (by omega))
  have a := size (B+1) (Nat.le_refl _)
  have b : (released ids B T (B+1)).length≤B :=
    Nat.le_trans List.filter_sublist.length_le (by simp)
  omega

#print axioms stable
end Fixed
end Geometry
end Rewire
end Envelope

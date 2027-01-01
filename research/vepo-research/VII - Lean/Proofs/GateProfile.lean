import GateGap
namespace Envelope
namespace CoverDAG
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q : Word → Prop} {F f D : Nat → Nat} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover

open Rewire Rewire.Geometry
variable {on : Bool}

theorem visible (w : Word) (a : Nat) (on : Bool) (p : i∈w) (q : j∈w) :
    Reach (history w a on) i j ↔ i=j := by
  have h := raiseBound (bound w a on) (show cap w≤ceiling w from Nat.le_add_right _ _)
  rw [← Duel.reach h (cut (finite w a on)) (equiv w a on) i j p q]
  constructor
  · rintro ⟨_,t⟩
    exact (selfOnly q t.1).symm
  rintro rfl
  exact ⟨0,(unitGate w a on).refl _ p⟩

theorem reachEq (w : Word) (a : Nat) :
    Leaves.ReachEq (members w) (history w a true) (history w a false) := by
  intro i j p q
  rw [visible w a true p q,visible w a false p q]

theorem profile (s : v⊆w) (l : 2≤v.length) :
    Exact (history w a true) (history w a false) v ↔
      Exact (gate w a true) (gate w a false) v := by
  have e := pure w a true v (fun _ p => s p) l
  have f := pure w a false v (fun _ p => s p) l
  constructor
  · intro t c n
    exact (e c n).trans ((t c n).trans (f c n).symm)
  intro t c n
  exact (e c n).symm.trans ((t c n).trans (f c n))

theorem hitGraph (m : Mixed w) (p : a∈w) :
    ¬Exact (history w a true) (history w a false) w :=
  fun e => separateScore m p ((profile (List.Subset.refl _) (HistoryShape.two m)).mp e)

theorem detect (m : Mixed w) (p : a∈w) :
    Agree Q (members w) (history w a true) (history w a false) ↔
      ¬∃ u, Trial Q u ∧ ∃ f, Ratio (u.map f) w := by
  have h := cut (finite w a true)
  have g := cut (finite w a false)
  constructor
  · rintro b ⟨u,r,f,t⟩
    have d := transportScores t r.1 m (extracted h g b r).2 id (by simp [Over,members])
    rw [List.map_id] at d
    exact hitGraph m p d
  intro z v j
  by_cases e : Mixed v
  · refine sound e ⟨reachEq w a,?_⟩
    intro u f t F o
    have b : u.map F⊆w := fun _ d => o _ d
    apply (profile b (by simpa using HistoryShape.two t)).mpr
    exact sameScore b (fun r => z ⟨u,⟨t,v,j,f⟩,F,r⟩)
  exact (alone h g e).mpr (HistoryCover.units (Rewire.units _ _) (Rewire.units _ _))

#print axioms visible
#print axioms reachEq
#print axioms profile
#print axioms hitGraph
#print axioms detect
end CoverDAG
end Envelope

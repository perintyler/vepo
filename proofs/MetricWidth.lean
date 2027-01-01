import MetricSmaller
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

namespace Geometry
open Duel.Data
variable {ids : Word} {T U : Winners.Table}
open Edits
variable {V A C : Winners.Table} {k : Nat} {ds : List Cell}
namespace Width
variable {m r : Nat}

theorem hammingFlip (ids ts T U) : hamming ids ts T U=hamming ids ts U T := by
  unfold hamming diffs
  simp only [bne_comm (a:=Edits.get T _) (b:=Edits.get U _)]

theorem flipEnough (h : Metric ids B T) (p : EquivData ids B T U) (a : Enough ids B m T U) :
    Enough ids B m U T := by
  intro i x k z e
  rw [← blockEq h.inside p.1 x]
  exact a i x k z (Ne.symm e)

theorem sufficient (h : Metric ids B T) (g : Metric ids B U) (p : EquivData ids B T U)
    (u : 0<m) (a : Enough ids B m T U) : Road ids B m T U := by
  generalize e : hamming ids (List.range B) T U=r
  induction r using Nat.strongRecOn generalizing T U with
  | ind r ih =>
    have part (A C : Winners.Table) (v : Metric ids B A) (w : Metric ids B C)
        (t : EquivData ids B A C) (d : Enough ids B m A C)
        (l : hamming ids (List.range B) A C=r) (z : ∃ i k, Lost ids B A C i k) :
        Road ids B m A C := by
      have b := held v w t
      obtain ⟨i,k,s⟩ := minimal v w b z
      have lt := smaller v w b s.1
      rw [l] at lt
      exact .join (oneBlock v w t d s)
        (ih _ lt (afterDrop v w b s) w (combineData (flipData (dropData v w t s.1)) t)
          (residual v w t d s) rfl)
    by_cases f : ∃ i k, Lost ids B T U i k
    · exact part _ _ h g p a e f
    by_cases z : ∃ i k, Lost ids B U T i k
    · exact back (part _ _ g h (flipData p) (flipEnough h p a) ((hammingFlip ..).trans e) z)
    refine singleton u ((criterion h g).mpr ⟨p,?_⟩)
    intro i b _ k y
    cases s : T i k <;> cases t : U i k <;> try rfl
    · exact False.elim (z ⟨i,k,b,y,by simp [t],s⟩)
    exact False.elim (f ⟨i,k,b,y,by simp [s],t⟩)

theorem exactWidth (h : Metric ids B T) (g : Metric ids B U) (p : EquivData ids B T U)
    (u : 0<m) : Road ids B m T U ↔ Enough ids B m T U :=
  ⟨needed,sufficient h g p u⟩

#print axioms exactWidth
end Width
end Geometry
end Rewire
end Envelope

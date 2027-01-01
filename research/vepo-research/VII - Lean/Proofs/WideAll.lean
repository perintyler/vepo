import WideBound
namespace Envelope
namespace HistoryWidth
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite

def Full (_ : Word) := True

theorem universal : Implies Q Full ↔ ∀ d, 2≤d → Wide Q d := by
  constructor
  · intro h d l
    simpa only [rangeWidth] using witness h (w:=List.range d) trivial (byRange l)
  intro h
  apply localLaw.mpr
  intro w _
  exact localLaw.mp (allWords.mpr (h w.length)) w (Nat.le_refl _)

theorem coversEvery : (∀ P, Implies Q P) ↔ ∀ d, 2≤d → Wide Q d :=
  ⟨fun h => universal.mp (h Full),fun h _ => compose (universal.mpr h)
    (includeAll fun _ _ => trivial)⟩

theorem noTest : ¬Testable Full := by
  intro h
  obtain ⟨d,t⟩ := cutoff.mp h
  have r := universal.mp t (d+2) (by omega)
  simp [Wide,HistoryAtom.One,rangeWidth] at r
  omega

theorem narrow : ¬Wide Skew 3 := by
  rintro ⟨w,⟨n,rfl⟩,h⟩
  have s : (skew n).eraseDups⊆[0,1] := by
    intro i t
    have := List.mem_eraseDups.mp t
    simp [skew] at this
    simpa using this.symm
  have := (Arms.distinct _).length_le_of_subset s
  simp at this
  unfold width at h
  omega

theorem neither : ¬Testable Skew ∧ ¬Implies Skew Full :=
  ⟨contrast.2,fun h => narrow (universal.mp h 3 (by decide))⟩

#print axioms universal
#print axioms coversEvery
#print axioms noTest
#print axioms neither
end HistoryWidth
end Envelope

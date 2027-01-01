import MetricRealization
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

abbrev EquivData (ids : Word) (B : Nat) (T U : Winners.Table) :=
  Edits.Same ids (List.range B) T U ∧ Stable ids (List.range B) T U

def Held (ids : Word) (T U : Winners.Table) :=
  ∀ i∈ids, ∀ j∈ids, T i j=U i j

def Tied (ids : Word) (T : Winners.Table) (i : Nat) :=
  ∃ j∈ids, i≠j ∧ (T i j).isSome=true ∧ (T j i).isSome=true

def Compatible (ids : Word) (B : Nat) (T U : Winners.Table) :=
  ∀ i∈ids, Tied ids T i → ∀ j<B, (T i j).isSome=(U i j).isSome

theorem unitsInput (h : Metric ids B T) : UnitRows (visible ids) (input ids B T) :=
  ⟨fun i m => dataLaw.mpr ⟨m,h.inside i m,h.self i m⟩,fun i j r =>
      h.zero i (dataLaw.mp r).1 j (dataLaw.mp r).2.1 (dataLaw.mp r).2.2⟩

theorem holdsOne (h : Metric ids B T) (p : EquivData ids B T U)
    (a : i∈ids) (b : j∈ids) (r : T i j=some d) : U i j=some d := by
  have g := detect (unitsInput h) (show visible ids j from b)
    (dataLaw.mpr ⟨a,h.inside _ b,r⟩)
  have m : Mark ids (List.range B) T (i,j) := by
    refine ⟨_,?_,by simp,g⟩
    intro x v
    simp [List.mem_replicate] at v
    rcases v with rfl|rfl <;> assumption
  exact (p.2 _ m).symm.trans r

theorem flipData (p : EquivData ids B T U) : EquivData ids B U T :=
  ⟨Edits.symm p.1,fun _ u => (p.2 _ ((marked p.1).mpr u)).symm⟩

theorem held (h : Metric ids B T) (g : Metric ids B U) (p : EquivData ids B T U) :
    Held ids T U := by
  intro i a j b
  cases e : T i j with
  | some d => exact (holdsOne h p a b e).symm
  | none =>
    cases f : U i j with
    | none => rfl
    | some d => exact e.symm.trans (holdsOne g (flipData p) a b f)

theorem tiedLaw (v : Held ids T U) (a : i∈ids) : Tied ids T i ↔ Tied ids U i := by
  unfold Tied
  exact exists_congr fun j => and_congr_right fun b => by rw [v _ a _ b,v _ b _ a]

theorem reachTogether (h : Metric ids B T) (a : i∈ids) (b : j∈ids) (z : k<B)
    (p : (T i j).isSome=true) (q : (T j i).isSome=true) :
    (T i k).isSome=(T j k).isSome := by
  obtain ⟨d,t⟩ := Option.isSome_iff_exists.mp p
  obtain ⟨n,s⟩ := Option.isSome_iff_exists.mp q
  apply Bool.eq_iff_iff.mpr
  simp only [Option.isSome_iff_exists]
  constructor
  · rintro ⟨_,r⟩
    obtain ⟨_,e,_⟩ := h.tri _ b _ a _ z _ _ s r
    exact ⟨_,e⟩
  rintro ⟨_,r⟩
  obtain ⟨_,e,_⟩ := h.tri _ a _ b _ z _ _ t r
  exact ⟨_,e⟩

#print axioms held
end Geometry
end Rewire
end Envelope

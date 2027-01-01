import MetricCheck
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
open Atomic
variable {ts : Word}
open Guarded
variable {q : Guarded.Query}

def pool (q : Query) (ids : Word) (B r j : Nat) (T : Winners.Table) :=
  (SearchWidth.pool q ids (List.range B) r j T).filter (Width.valid ids B)

def found (q : Query) (ids : Word) (B r m j : Nat) (T : Winners.Table) :=
  Flood.run (SearchWidth.close ids (List.range B) m) T (pool q ids B r j T)

def Seen (q : Query) (ids : Word) (B r m j : Nat) (T U : Winners.Table) :=
  ∃ V ∈ found q ids B r m j T, Agree ids (List.range B) U V

theorem accept (c : Correct q) (p : U∈pool q ids B r j T) :
    Metric ids B U ∧ Edits.Same ids (List.range B) T U :=
  ⟨validLaw.mp (List.mem_filter.mp p).2,SearchWidth.accepted c (List.mem_filter.mp p).1⟩

theorem covers (c : Correct q) (h : Metric ids B T) (g : Metric ids B U) (z : j<B)
    (b : Capping.Small ids (List.range B) r U) (p : Edits.Same ids (List.range B) T U) :
    ∃ V ∈ pool q ids B r j T, Agree ids (List.range B) (select T U [j]) V := by
  obtain ⟨V,v,e⟩ := SearchWidth.covers c (List.mem_range.mpr z) b p
  exact ⟨V,List.mem_filter.mpr ⟨v,validLaw.mpr (agreeMetric (splice h g p _) e)⟩,e⟩

theorem sound (c : Correct q) (h : Metric ids B T) (v : Seen q ids B r m j T U) :
    Road ids B m T U := by
  obtain ⟨V,f,e⟩ := v
  have a : ∀ X ∈ found q ids B r m j T, Road ids B m T X := by
    apply Flood.invariant
    · intro x y
      obtain rfl := List.mem_singleton.mp y
      exact sameBox h (fun _ _ => rfl)
    intro y t x p l
    obtain ⟨g,u⟩ := accept c t
    exact .join p (.move (ends p).2.1 g (Edits.trans (Edits.symm (ends p).2.2) u)
      (of_decide_eq_true l))
  exact .join (a V f) (sameBox (ends (a V f)).2.1 (fun _ z => (e _ z).symm))

#print axioms sound
end Width
end Geometry
end Rewire
end Envelope

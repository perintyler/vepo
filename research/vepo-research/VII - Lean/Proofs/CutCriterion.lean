import CutDifference
namespace CutModel

theorem sorted (fs : List File) : ∀ p∈keys fs, p.1≤p.2 := by
  intro p q
  obtain ⟨f,_,rfl⟩ := List.mem_map.mp (List.mem_eraseDups.mp q)
  simp [key]
  omega

theorem cutLaw (fs : List File) (F : Pair → Table) :
    Cuts (evalPairs (keys fs) F) ↔ Regular (keys fs) F := by
  constructor
  · intro a p h d
    have v := sorted fs p h
    have z := isolate p (by omega) (keys fs) F (distinct _) (sorted fs)
    rw [ite_eq_left h] at z
    have := necessary a (pulse p.1) (pulse p.2)
    simp only [diff] at z
    omega
  intro a
  exact ⟨assemble F (keys fs),fun x =>
    ⟨⟨fun _ => false,compileLaw a x _⟩,fun h => by simp [compileLaw a]⟩⟩

theorem criterion (fs : List File) : Cuts (price fs) ↔ Regular (keys fs) (group fs) := by
  rw [← cutLaw,funext (grouped fs)]

def compile (fs : List File) := assemble (group fs) (keys fs)

theorem exactCut (fs : List File) (a : Cuts (price fs)) (x h : Bits) :
    value (compile fs) x h = price fs x :=
  (compileLaw ((criterion fs).mp a) x h).trans (grouped fs x)

#print axioms criterion
#print axioms exactCut
end CutModel

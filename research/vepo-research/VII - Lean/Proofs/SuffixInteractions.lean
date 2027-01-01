import SuffixCorners
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

def evaluate (v : Quad) : Int :=
  -2*((v.1.headD 0 : Int)+v.2.1.headD 0-v.2.2.1.headD 0-v.2.2.2.headD 0)

def interactions (t : Word) (ss : List Site) (i j : Nat) :=
  ((outputs (sync t i j) (init t) ss).map evaluate).eraseDups

theorem readout (t : Word) (ss : List Site) (i j : Nat) (x : Bits) :
    evaluate (together t ss i j x)=mixed (energy t ss) i j x := by
  rw [cancel]
  simp only [together,evaluate,runTable,front,mixed]

theorem interactionsLaw (t : Word) (ss : List Site) (i j : Nat) (d : Int) :
    d∈interactions t ss i j ↔ ∃ x, mixed (energy t ss) i j x=d := by
  rw [interactions,List.mem_eraseDups,List.mem_map]
  constructor
  · rintro ⟨q,m,rfl⟩
    obtain ⟨x,rfl⟩ := (outputsLaw ..).mp m
    exact ⟨x,by rw [syncLaw,readout]⟩
  rintro ⟨x,rfl⟩
  exact ⟨_,(outputsLaw ..).mpr ⟨x,rfl⟩,by rw [syncLaw,readout]⟩

def hidden : List Site := [⟨0,[none],[]⟩,⟨1,[none],[]⟩,⟨2,[none],[]⟩]

theorem hiddenEdge :
    mixed (energy [none] hidden) 0 1 (fun _ => false)=0 ∧
    2∈interactions [none] hidden 0 1 := by decide

#print axioms interactionsLaw
#print axioms hiddenEdge
end Residual
end Alignment
end CutModel

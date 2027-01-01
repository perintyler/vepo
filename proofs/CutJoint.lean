import CutRespond
namespace CutModel
namespace Residue
open Flow

def Joint (g : Net) (p : Pin) (u : Bool) (q : Pin) (v : Bool) :=
  ∃ x h, MinimumCut g x h ∧ side x h p=u ∧ side x h q=v

theorem trivialCut (g : Net) :
    MinimumCut g (solve g.arcs).x (solve g.arcs).h :=
  fun y k => ((Flow.optimum g).2 y k).2

theorem pairs (g : Net) (R : Request) : Feasible g R ↔
    ∀ p u q v, R p u → R q v → Joint g p u q v := by
  constructor
  · rintro ⟨x,h,m,t⟩ p u q v a b
    exact ⟨x,h,m,t _ _ a,t _ _ b⟩
  intro a
  apply (criterion ..).mpr
  intro p q u v w
  have j : Joint g p true q false := by
    rcases u with rfl|e <;> rcases v with rfl|f
    · exact ⟨_,_,trivialCut g,rfl,rfl⟩
    · obtain ⟨x,h,m,z,_⟩ := a _ _ _ _ f f
      exact ⟨x,h,m,rfl,z⟩
    · obtain ⟨x,h,m,z,_⟩ := a _ _ _ _ e e
      exact ⟨x,h,m,z,rfl⟩
    exact a _ _ _ _ e f
  obtain ⟨x,h,m,t,z⟩ := j
  have k : side x h q=true := follow ((residual ..).mp m) w t
  rw [z] at k
  contradiction

#print axioms pairs
end Residue
end CutModel

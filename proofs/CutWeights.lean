import CutStress
namespace CutModel
namespace Stress

def stats (t : Table) := (prepare (files t)).map fun c =>
  (c.2.offset,(Flow.solve c.2.arcs).steps)

theorem count (t : Table) (w : Nat) (d : delta t≤0) (h : ∀ a b, 0≤t a b)
    (z : t false false=0) (k : (pairNet (0,1) t).offset= -(w : Int)) :
    stats t=some (-(w : Int),w) := by
  let g := merge (pairNet (0,1) t) ⟨0,[]⟩
  have a : prepare (files t)=some (Flow.probe,g) := preparedOne t d
  have b : g.offset= -(w : Int) := by simp [g,merge,k]
  have c (x y : Bits) : value g x y=t (x 0) (x 1) := by
    rw [prepared a]
    simp [files,price,flipBits,Flow.probe]
  obtain ⟨u,v⟩ := Flow.optimum g
  have l := (v Flow.probe Flow.probe).2
  rw [c,c,show Flow.probe 0=false from rfl,show Flow.probe 1=false from rfl,z] at l
  rw [c,b] at u
  have p := h ((Flow.solve g.arcs).x 0) ((Flow.solve g.arcs).x 1)
  have j : (Flow.solve g.arcs).steps=w := by omega
  unfold stats
  rw [a,Option.map_some]
  simp [j,b]

theorem weights (w : Nat) :
    stats (cross w)=some (0,0) ∧ stats (disagree w)=some (-(w : Int),w) := by
  constructor
  · apply count (cross w) 0
    · simp [delta,cross]
    · intro a b
      unfold cross
      split <;> omega
    · rfl
    · simp [pairNet,unary,merge,delta,cross]
      split <;> simp only <;> omega
  apply count
  · simp [delta,disagree];omega
  · intro a b
    unfold disagree
    split <;> omega
  · rfl
  simp [pairNet,unary,merge,delta,disagree]
  split <;> simp only <;> omega

#print axioms weights
end Stress
end CutModel

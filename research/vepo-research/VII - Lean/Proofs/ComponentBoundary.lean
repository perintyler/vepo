import ComponentTie
namespace Envelope
namespace Competition
open Prefix MaxKey Copies Residual
variable {H : Row} {I : Nat → Prop} {u v w z : Word} {i j m n B : Nat}

namespace Tie

theorem noEdge (e : Edge table seen high i j) : i=j := by
  have no (t : Faces table seen high 0 1) : False := by
    obtain ⟨w,_,p,q⟩ := t
    have := Prune.uniquePick p (highWins q)
    omega
  obtain ⟨⟨w,o,p,q⟩,⟨z,r,y,h⟩⟩ := e
  rcases boundID p.1 ((pick p.1).mp p).1 with rfl|rfl <;>
    rcases boundID y.1 ((pick y.1).mp y).1 with rfl|rfl
  · rfl
  · exact False.elim (no ⟨w,o,p,q⟩)
  · exact False.elim (no ⟨z,r,y,h⟩)
  rfl

theorem selfLabel (i : Nat) : label (Edge table seen high) i = i := by
  have aux {j} (p : Link (Edge table seen high) i j) : j=i := by
    induction p with
    | same => rfl
    | step _ e ih => exact (noEdge e).symm.trans ih
  exact aux (leastLink _ i).choose_spec.1

theorem insufficient :
    (∀ i j, Edge table seen high i j → EqualAt table high low i j) ∧
    (∀ i, (key table seen high i).map Prod.snd = (key table seen low i).map Prod.snd) ∧
    ¬ OldOnly table seen high low := by
  refine ⟨fun i j e => ?_,fun i => ?_,?_⟩
  · rw [noEdge e]
    unfold EqualAt;omega
  · by_cases h : Live table seen high i
    · simp [key,h,(sameLive i).mp h,selfLabel,costs.2]
    simp [key,h,mt (sameLive i).mpr h]
  intro t
  have y := (t [] (by simp [Over]) 1).mp (highWins (by simp [high,Common,Reach,table]))
  rw [List.append_nil] at y
  have z := ((pick y.1).mp y).2 0 (by simp [Common,Reach,table,low])
  simp [Before,costs.2] at z

#print axioms insufficient
end Tie
end Competition
end Envelope

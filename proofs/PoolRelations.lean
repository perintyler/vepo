import PoolLoss
namespace Envelope
namespace Pool
open Copies Cells QueryDAG Transcript
variable {I : Nat → Prop} {E : Extension} {H G : Row}
variable {m a i j n x y : Nat} {w : Word}

theorem scalarLoss (a : Nat) (l : 2 ≤ w.length) (b : Best (Scalar.data m 0) w j n) :
    ∃ i, Best (Scalar.data m a) w i n ∧ Loss a j i := by
  by_cases e : j=a
  · subst j
    have u : Scalar.totals m a w n := by
      rw [Scalar.sameTotals,← Scalar.sameTotals m 0]
      exact ⟨l,a,b⟩
    obtain ⟨_,i,d⟩ := u
    obtain rfl := Scalar.score d
    have z := b.2 _ _ (Scalar.tied l d.1)
    unfold Before at z
    exact ⟨_,d,by omega,by simp⟩
  exact ⟨j,Scalar.other l b e,Nat.le_refl _,fun _ => rfl⟩

theorem graphLoss (m a : Nat) :
    Preserves (vis m) (row m 0) (row m a) (Loss (sink m a)) := by
  intro w o l j n b
  by_cases d : Mixed w
  · obtain ⟨i,rfl⟩ := shared d b.1
    obtain ⟨k,f,rfl⟩ := down o b
    obtain ⟨c,v,t,g⟩ := scalarLoss a (by simpa [QueryDAG.project] using l) f
    exact ⟨_,raise o d v,by unfold sink;omega,fun h => by unfold sink at *;grind⟩
  obtain ⟨x,r⟩ := List.exists_mem_of_ne_nil w (fun e => by simp [e] at l)
  have y : ∀ a, Best (row m a) w x 0 := fun a => single a (o x r) r
    (fun y u => Classical.byContradiction fun e => d ⟨y,u,x,r,e⟩)
  obtain ⟨rfl,rfl⟩ := unique b (y 0)
  exact ⟨_,y a,Nat.le_refl _,fun _ => rfl⟩

theorem graphBack (m a : Nat) :
    Preserves (vis m) (row m a) (row m 0) (fun i j => j≤i) := by
  intro w o l j n b
  have z : totals m 0 w n := by rw [← scalar m a];exact ⟨j,l,b⟩
  obtain ⟨i,_,v⟩ := z
  obtain ⟨c,y,t,_⟩ := graphLoss m a w o l _ _ v
  exact ⟨_,v,(unique y b).1 ▸ t⟩

theorem switchCost (m a b : Nat) :
    Preserves (vis m) (BinaryQuery.data m a) (BinaryQuery.data m b) (fun _ _ => True) := by
  intro w _ l j n h
  have r : BinaryQuery.totals m b w n := by
    rw [(BinaryQuery.scalar m b).trans (BinaryQuery.scalar m a).symm]
    exact ⟨j,l,h⟩
  obtain ⟨i,_,g⟩ := r
  exact ⟨i,g,trivial⟩

#print axioms graphLoss
#print axioms graphBack
end Pool
end Envelope

import RankedExample
namespace Envelope
namespace OrderedDepth
open RankedFork
variable {ids w xs ys zs bs : Word} {a b i j x y c n m B d k e T : Nat} {q : Test} {v : Bool}

def Cut (ids : Word) (q : Test) :=
  (∃ v, q=fun _ => v) ∨ (∃ a∈ids, q=RankedFork.high a)

def Flat (ids xs : Word) :=
  ∀ q, Cut ids q → ∀ i∈xs, ∀ j∈xs, q i=q j

inductive Normal (ids : Word) : Nat → Word → Prop
  | leaf {k : Nat} {xs : Word} : Flat ids xs → xs.length≤k+1 → Normal ids k xs
  | fork {k : Nat} {xs : Word} (t : Test) : Cut ids t → (∀ v, Normal ids k (part xs t v)) →
      Normal ids (k+1) xs

theorem small (d : xs.Nodup) (s : xs ⊆ [a]) : Normal ids k xs := by
  refine .leaf ?_ (Nat.le_trans (d.length_le_of_subset s) (by simp))
  intro q _ i t j r
  rw [List.mem_singleton.mp (s t),List.mem_singleton.mp (s r)]

theorem addLeaf (d : xs.Nodup) (r : Flat ids (part xs (eqTo a) false))
    (l : (part xs (eqTo a) false).length≤k+1) : Normal ids (k+1) xs := by
  let ys := part xs (eqTo a) false
  have old : ∀ i∈xs, i≠a → i∈ys := fun i v n => inside.mpr ⟨v,by simp [eqTo,n]⟩
  by_cases h : Flat ids xs
  · have sub : xs ⊆ a::ys := by
      intro i m
      by_cases u : i=a
      · simp [u]
      exact List.mem_cons_of_mem _ (old i m u)
    exact .leaf h (Nat.le_trans (d.length_le_of_subset sub) (Nat.succ_le_succ l))
  unfold Flat at h
  simp only [Classical.not_forall] at h
  obtain ⟨q,g,i,u,j,t,f⟩ := h
  have apart : ∀ x∈ys, q x≠q a := by
    intro x p b
    have same : ∀ z∈xs, q z=q a := by
      intro z m
      by_cases e : z=a
      · rw [e]
      exact (r q g _ (old _ m e) _ p).trans b
    exact f ((same _ u).trans (same _ t).symm)
  refine .fork q g ?_
  intro v
  have dd : (part xs q v).Nodup := d.filter _
  by_cases p : q a=v
  · apply small (a:=a) dd
    intro y e
    obtain ⟨m,z⟩ := inside.mp e
    exact List.mem_singleton.mpr (Classical.byContradiction
      (fun b => apart y (old y m b) (z.trans p.symm)))
  have sub : part xs q v ⊆ ys := by
    intro y e
    obtain ⟨m,z⟩ := inside.mp e
    exact old _ m (by rintro rfl;contradiction)
  exact .leaf (fun q t _ i _ j => r q t _ (sub i) _ (sub j))
    (Nat.le_trans (dd.length_le_of_subset sub) l)

#print axioms addLeaf
end OrderedDepth
end Envelope

import RankedSplit
namespace Envelope
namespace RankedFork
open AuditWalk Leaves
variable {I : Nat → Prop} {ids w xs : Word} {a b i j x y c n m B d k e T : Nat} {E : Extension}

variable {α : Type} {f : Nat → α → Bool} {qs : List α} {q : α}

def Identifies (xs : Word) (f : Nat → α → Bool) (qs : List α) :=
  ∀ i∈xs, ∀ j∈xs, (∀ t∈qs, f i t=f j t) → i=j

theorem firstBit (p : Identifies xs f (q::qs)) (v : i∈xs) (w : j∈xs)
    (d : i≠j) (t : ∀ x∈qs, f i x=f j x) : f i q≠f j q := by
  intro e
  apply d
  apply p _ v _ w
  intro x m
  rcases List.mem_cons.mp m with rfl|r
  · exact e
  exact t x r

theorem dropOne (h : Compatible xs f) (p : Identifies xs f (q::qs)) (u : a∈xs)
    (v : b∈xs) (r : a≠b) (t : ∀ x∈qs, f a x=f b x) (l : xs.Nodup) :
    Identifies (xs.erase a) f qs := by
  intro i z j w s
  by_cases e : i=j
  · exact e
  have m := List.erase_subset z
  have n := List.erase_subset w
  have da := firstBit p u v r t
  have di := firstBit p m n e s
  have g : ∀ x∈qs, f a x=f i x := fun x k =>
    h q x _ u _ v _ m _ n da di (t x k) (s x k)
  have ai : a≠i := by rintro rfl;exact l.not_mem_erase z
  have aj : a≠j := by rintro rfl;exact l.not_mem_erase w
  have y := firstBit p u m ai g
  have z := firstBit p u n aj (fun x k => (g x k).trans (s x k))
  cases e₁ : f a q <;> cases e₂ : f i q <;> cases e₃ : f j q <;> simp [e₁,e₂,e₃] at di y z

theorem fixedBound (d : xs.Nodup) (h : Compatible xs f) (p : Identifies xs f qs) :
    xs.length≤qs.length+1 := by
  induction qs generalizing xs with
  | nil =>
    by_cases e : xs=[]
    · simp [e]
    obtain ⟨i,m⟩ := List.exists_mem_of_ne_nil xs e
    have a : xs ⊆ [i] := fun _ v => List.mem_singleton.mpr (p _ v _ m (by simp))
    exact d.length_le_of_subset a
  | cons q qs ih =>
    rw [List.length_cons]
    by_cases t : Identifies xs f qs
    · have := ih d h t;omega
    unfold Identifies at t
    obtain ⟨a,u,b,v,w,r⟩ := by
      simp only [Classical.not_forall] at t
      exact t
    have sub : xs.erase a ⊆ xs := List.erase_subset
    have g : Compatible (xs.erase a) f := fun x y i m j n k s z l =>
      h x y i (sub m) j (sub n) k (sub s) z (sub l)
    have e := ih (d.erase a) g (dropOne h p u v r w d)
    rw [List.length_erase_of_mem u] at e
    omega

#print axioms fixedBound
end RankedFork
end Envelope

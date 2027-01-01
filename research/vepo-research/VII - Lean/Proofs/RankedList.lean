import RankedLanguage
namespace Envelope
namespace RankedFork
open AuditWalk Leaves
variable {I : Nat → Prop} {ids w xs : Word} {a b i j x y c n m B d k e T : Nat} {E : Extension}

def Listed (I : Nat → Prop) (B : Nat) (xs : Word) := ∀ i∈xs, World I B i

theorem nameAll (h : Below I B) (m : Many I) (g : Listed I B xs) (T : Nat) :
    ∃ qs : List (Request I B), ForkTests.Spaced T qs ∧ qs.length=xs.length ∧
      ∀ p : Policies I B, ∀ i∈xs, ∀ j, World I B j →
        (∀ t∈qs, bit p i t=bit p j t) → i=j := by
  induction xs generalizing T with
  | nil => exact ⟨[],trivial,rfl,by simp⟩
  | cons i xs ih =>
    have v := g i List.mem_cons_self
    obtain ⟨q,l,f⟩ := singleton h m v T
    obtain ⟨U,b⟩ := q.val.val.good.legal.1
    obtain ⟨qs,s,r,w⟩ := ih (fun _ u => g _ (List.mem_cons_of_mem _ u)) (U+T)
    refine ⟨q::qs,⟨l,U+T,by omega,fun _ u => Nat.lt_of_lt_of_le (b _ u) (by omega),s⟩,
      by simp [r],?_⟩
    intro p x t j y e
    rcases List.mem_cons.mp t with rfl|a
    · exact ((f j y p).mp ((e _ List.mem_cons_self) ▸ (f _ v p).mpr rfl)).symm
    exact w p _ a _ y (fun _ u => e _ (List.mem_cons_of_mem _ u))

theorem fixedExact (h : Below I B) (m : Many I) (d : xs.Nodup) (g : Listed I B xs)
    (T : Nat) :
    (∃ qs : List (Request I B), ForkTests.Spaced T qs ∧ qs.length≤k ∧
      ∀ p : Policies I B, Identifies xs (bit p) qs) ↔ xs.length≤k+1 := by
  constructor
  · rintro ⟨qs,_,l,v⟩
    let p : Policies I B := fun _ => Ballot.lead _ _
    have := fixedBound d (compatible h p g) (v p)
    omega
  intro t
  cases xs with
  | nil => exact ⟨[],trivial,by simp,by simp [Identifies]⟩
  | cons x xs =>
    obtain ⟨qs,s,l,b⟩ := nameAll (xs:=xs) h m (fun _ u => g _ (List.mem_cons_of_mem _ u)) T
    rw [List.length_cons] at t
    refine ⟨qs,s,by omega,?_⟩
    intro p i u j v e
    rcases List.mem_cons.mp u with rfl|a
    · rcases List.mem_cons.mp v with rfl|a
      · rfl
      exact (b p _ a _ (g _ u) (fun q w => (e q w).symm)).symm
    exact b p _ a _ (g _ v) e

#print axioms fixedExact
end RankedFork
end Envelope

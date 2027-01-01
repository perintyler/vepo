import RankedTransfer
namespace Envelope
namespace RankedFork
open AuditWalk Leaves
variable {I : Nat → Prop} {ids w xs : Word} {a b i j x y c n m B d k e T : Nat} {E : Extension}

def Shape (I : Nat → Prop) (B : Nat) (A : Nat → Prop) :=
  (∀ i, World I B i → ¬A i) ∨ (∀ i, World I B i → A i) ∨
  (∃ r, World I B r ∧ ∀ i, World I B i → (A i ↔ i=r)) ∨
  (∃ t, I t ∧ ∀ i, World I B i → (A i ↔ t≤i))

theorem shape (h : Below I B) (l : Late B E) (u : c<B) :
    Shape I B (fun i => Picks (Path E (row I B i)) w c) := by
  let A := fun i => Picks (Path E (row I B i)) w c
  by_cases a : I c
  · by_cases g : ∃ i, World I B i ∧ i<B ∧ A i
    · obtain ⟨i,v,r,p⟩ := g
      by_cases b : ∃ j, World I B j ∧ j<c ∧ A j
      · obtain ⟨j,t,d,y⟩ := b
        exact .inr (.inl (fun _ z => ascend l t z a (by omega) (by omega) y))
      refine .inr (.inr (.inr ⟨c,a,?_⟩))
      intro j z
      exact ⟨fun t => Nat.le_of_not_gt (fun f => b ⟨j,z,f,t⟩),fun f =>
        ascend l v z a r (fun _ => f) p⟩
    by_cases y : A B
    · refine .inr (.inr (.inl ⟨B,⟨Nat.le_refl _,fun t => Nat.lt_irrefl _ (h _ t)⟩,?_⟩))
      intro i v
      exact ⟨fun t => Nat.le_antisymm v.1 (Nat.le_of_not_gt (fun f => g ⟨i,v,f,t⟩)),by rintro rfl;exact y⟩
    refine .inl ?_
    intro i v t
    rcases Nat.eq_or_lt_of_le v.1 with rfl|f
    · exact y t
    exact g ⟨i,v,f,t⟩
  have only : ∀ i, A i → i=c := by
    rintro i ⟨m,_,s,_⟩
    obtain ⟨x,t⟩ := List.exists_mem_of_ne_nil w (by intro e;rw [e] at m;simp at m)
    obtain ⟨_,p⟩ := Copies.common s x t
    exact (outside l a u p).symm
  by_cases p : A c
  · exact .inr (.inr (.inl ⟨c,⟨Nat.le_of_lt u,a⟩,fun i _ =>
      ⟨only i,by rintro rfl;exact p⟩⟩))
  exact .inl (fun i _ t => p (only i t ▸ t))

abbrev Request (I : Nat → Prop) (B : Nat) := Ballot.Stable I B
abbrev Policies (I : Nat → Prop) (B : Nat) := Nat → Ballot.Policy I B

open Classical in
noncomputable def bit (p : Policies I B) (i : Nat) (q : Request I B) :=
  decide (Ballot.sees (p i) (row I B i) q.val)

theorem read (h : Below I B) (p : Policies I B) (q : Request I B) :
    bit p i q=true ↔ Picks (Path q.val.val.extension (row I B i)) q.val.val.word q.val.val.target := by
  simp only [bit,decide_eq_true_eq]
  have t := q.property (row I B i) (bounded h) (p i) (Ballot.lead _ _)
  exact t.trans (and_iff_right q.val.val.good.many).symm

theorem classified (h : Below I B) (p : Policies I B) (q : Request I B) :
    Shape I B (fun i => bit p i q=true) := by
  simp only [Shape,read h]
  exact shape h q.val.val.good.late q.val.val.small

#print axioms shape
#print axioms classified
end RankedFork
end Envelope

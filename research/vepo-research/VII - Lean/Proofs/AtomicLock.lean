import AtomicStar
namespace Envelope
namespace Atomic
open Edits Winners Duel.Data
variable {T U V A : Table} {ids ts s : Word} {k j x : Nat} {p : Nat → Prop}

theorem pairAnswer (m : 3 ∈ ids) (o : x ∈ ids) (d : x ≠ 3) :
    Best (row ids trio (star false)) [3,x] 0 6 := by
  constructor
  · exact (moving (by simp [Over,visible,m,o])).mpr (by simp [score,sides,d])
  intro c n s
  simp [Sum,row,Duel.Data.restrict,trio,m,o,star,d] at s
  unfold Before
  split at s <;> simp_all <;> split at * <;> simp_all <;> omega

theorem totalSix (m : 3 ∈ ids) (o : x ∈ ids) (d : x ≠ 3)
    (h : Edits.Same ids trio (star false) T) :
    ∃ a b, T 3 0 = some a ∧ T x 0 = some b ∧ a+b=6 := by
  have e := ((law.mp h).2 [3,x] (by simp [Over,visible,m,o]) (by simp) _ _).mp
    (pairAnswer m o d)
  obtain ⟨a,_,u,⟨b,_,v,z,t⟩,r⟩ := e.1
  change _ = 0 at z
  exact ⟨a,b,by simpa [Duel.Data.restrict,trio] using u.2,
    by simpa [Duel.Data.restrict,trio] using v.2,by omega⟩

theorem block (m : 3 ∈ ids)
    (h : Edits.Same ids trio (star false) T) (g : Edits.Same ids trio (star false) U)
    (d : T 3 0 ≠ U 3 0) : width ids ≤ hamming ids trio T U := by
  apply (distinct _).length_le_of_subset
  rintro ⟨x,j⟩ s
  obtain ⟨o,z⟩ := inNames.mp s
  change j=0 at z
  subst j
  refine diffLaw.mpr ⟨⟨o,by simp [trio]⟩,?_⟩
  change T x 0 ≠ U x 0
  by_cases e : x=3
  · exact e.symm ▸ d
  obtain ⟨a,b,u,v,t⟩ := totalSix m o e h
  obtain ⟨f,l,w,r,i⟩ := totalSix m o e g
  rw [u,w] at d
  rw [v,r]
  simp only [ne_eq,Option.some.injEq] at *
  omega

theorem lock (m : 3 ∈ ids) (l : k < width ids) (w : Linked ids trio k T U)
    (a : Edits.Same ids trio (star false) T) : T 3 0 = U 3 0 := by
  induction w with
  | base e => exact e (3,0) ⟨m,by decide⟩
  | step h b _ =>
    exact Classical.byContradiction fun ne =>
      (Nat.not_le_of_gt l) (Nat.le_trans (block m a (Edits.trans a h) ne) b)
  | join r _ f g => exact (f a).trans (g (Edits.trans a (endpoints r)))

theorem sharp (m : 3 ∈ ids) :
    Linked ids trio k (star false) (star true) ↔ width ids ≤ k := by
  constructor
  · intro w
    exact Nat.le_of_not_gt fun z => by
      have := lock m z w (Edits.refl _ _ _)
      simp [star] at this
  intro l
  have w := upper (twins ids)
  generalize star false = T, star true = U at w ⊢
  induction w with
  | base e => exact .base e
  | step h b y => exact .step h (Nat.le_trans b l) y
  | join _ _ a b => exact .join a b

theorem family (d : Nat) (h : 2 ≤ d) :
    let inputs := List.range' 3 d
    inputs.Nodup ∧ inputs.length = d ∧ (∀ i ∈ inputs, i ∉ trio) ∧
    Edits.Same inputs trio (star false) (star true) ∧
    ∀ n, Linked inputs trio n (star false) (star true) ↔ d ≤ n := by
  dsimp only
  refine ⟨List.nodup_range',List.length_range',?_,twins _,fun n => ?_⟩
  · intro i m
    simp [List.mem_range'] at m
    simp [trio];omega
  have m : 3 ∈ List.range' 3 d := List.mem_range'.mpr ⟨0,by omega,by simp⟩
  rw [sharp m,count List.nodup_range',List.length_range']

#print axioms family
end Atomic
end Envelope

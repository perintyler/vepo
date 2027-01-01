import ClassPeel
namespace Envelope
namespace Classes
open PairOracle FixedLoss
variable {Q R α : Type} {m a b i j k n : Nat} {ps : List Pair} {xs ys : Word} {F : Nat → α}

open Classical in
noncomputable def others (xs : Word) (F : Nat → α) (y : α) :=
  xs.filter (fun i => decide (F i≠y))

theorem outsider {y : α} : i ∈ others xs F y ↔ i ∈ xs ∧ F i≠y := by
  simp [others]

theorem skip (y : α) (s : Inside m xs) :
    ∃ ps, Work m F xs ps ∧ ps.length = need (others xs F y).length 2 := by
  obtain ⟨c,l⟩ := batchLaw 2 (others xs F y)
  refine ⟨_,?_,l⟩
  intro i u j v e
  have neq : i≠j := by grind
  by_cases z : F i=y
  · rw [gapSymm]
    exact Nat.le_trans (c j (outsider.mpr ⟨v,by grind⟩)) (upper _ (s _ v) (Ne.symm neq))
  exact Nat.le_trans (c i (outsider.mpr ⟨u,z⟩)) (upper _ (s _ u) neq)

theorem missing (d : xs.Nodup) (w : Work m F xs ps) (u : i ∈ xs) (z : hits i ps=0) :
    need (others xs F (F i)).length 2 ≤ ps.length := by
  have c : Cover (others xs F (F i)) 2 ps := by
    intro j v
    obtain ⟨r,e⟩ := outsider.mp v
    have := w j r i u e
    have := Guaranteed.meeting ps m j i
    omega
  exact capacity c (List.Nodup.sublist List.filter_sublist d)

def Budget (xs : Word) (F : Nat → α) (k : Nat) :=
  (∃ y, need (others xs F y).length 2 ≤ k) ∨
  (∃ p, Matching F xs p ∧ packed xs.length p ≤ k)

theorem dichotomy (d : xs.Nodup) (s : Inside m xs) :
    (∃ ps, Work m F xs ps ∧ ps.length ≤ k) ↔ Budget xs F k := by
  constructor
  · rintro ⟨ps,w,l⟩
    by_cases z : ∃ i ∈ xs, hits i ps=0
    · obtain ⟨i,r,g⟩ := z
      exact .inl ⟨_,Nat.le_trans (missing d w r g) l⟩
    have c : Cover xs 1 ps := fun _ t => Nat.pos_of_ne_zero (fun e => z ⟨_,t,e⟩)
    obtain ⟨p,g,e⟩ := compress d (F:=F) (m:=m) (ps:=ps) ⟨c,w⟩
    exact .inr ⟨p,g,Nat.le_trans e l⟩
  rintro (⟨y,l⟩|⟨p,g,l⟩)
  · obtain ⟨ps,w,b⟩ := skip (F:=F) y s
    exact ⟨_,w,Nat.le_trans (Nat.le_of_eq b) l⟩
  obtain ⟨ps,w,b⟩ := construct g d s
  exact ⟨_,w.2,Nat.le_trans (Nat.le_of_eq b) l⟩

#print axioms dichotomy
end Classes
end Envelope

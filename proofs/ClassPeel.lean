import ClassPacking
namespace Envelope
namespace Classes
open PairOracle FixedLoss
variable {Q R α : Type} {m a b i j k n : Nat} {ps : List Pair} {xs ys : Word} {F : Nat → α}

theorem peel {p : Pair} {us vs : List Pair}
    (r : Guaranteed.touched i p) (t : Guaranteed.touched j p) (z : i≠j)
    (d : xs.Nodup) (h : Live m F xs (us++p::vs)) :
    Live m F (delete xs i j) (us++vs) := by
  have u (x) (g : x ∈ delete xs i j) : x≠p.1 ∧ x≠p.2 := by
    have := (rest d).mp g
    unfold Guaranteed.touched at *
    grind
  constructor
  · intro x g
    have f := h.1 _ ((rest d).mp g).2.2
    have b := u _ g
    rw [add,hits] at f
    rw [add]
    grind
  intro x g y w e
  have f := h.2 _ ((rest d).mp g).2.2 _ ((rest d).mp w).2.2 e
  have b := u _ g
  have c := u _ w
  have eq : oracle m x p = oracle m y p := by simp [oracle,bit,b.1,b.2,c.1,c.2]
  rw [Guaranteed.plus,gap,ite_eq_left eq] at f
  rw [Guaranteed.plus]
  omega

theorem compress (d : xs.Nodup) (h : Live m F xs ps) :
    ∃ k, Matching F xs k ∧ packed xs.length k ≤ ps.length := by
  suffices aux : ∀ n, ∀ ps : List Pair, ps.length=n → ∀ xs : Word, xs.Nodup → Live m F xs ps →
      ∃ k, Matching F xs k ∧ packed xs.length k ≤ ps.length from aux _ ps rfl _ d h
  intro n
  induction n using Nat.strongRecOn with
  | ind n ih =>
    rintro ps rfl xs d h
    by_cases z : ∃ p ∈ ps, ∃ i ∈ Light xs ps, ∃ j ∈ Light xs ps, i≠j ∧
        Guaranteed.touched i p ∧ Guaranteed.touched j p
    · obtain ⟨p,r,i,v,j,w,e,b,c⟩ := z
      have f := Guaranteed.meeting ps m i j
      rw [ite_eq_left (show ∃ p ∈ ps, Guaranteed.touched i p ∧ Guaranteed.touched j p from
        ⟨p,r,b,c⟩)] at f
      simp only [Light,List.mem_filter,beq_iff_eq] at v w
      have same : F i=F j := by
        apply Classical.byContradiction
        intro g
        have := h.2 _ v.1 _ w.1 g
        omega
      obtain ⟨us,vs,rfl⟩ := List.append_of_mem r
      obtain ⟨k,g,l⟩ := ih (us++vs).length (by simp) _ rfl _ ((d.erase i).erase j) (peel b c e d h)
      refine ⟨_,.step v.1 w.1 e same g,?_⟩
      have len := length d v.1 w.1 e
      unfold delete at len
      simp only [packed,List.length_append,List.length_cons] at l ⊢
      omega
    have f := Guaranteed.bulk xs ps h.1
    have r := DirectSum.monotone xs (fun i => hits i ps)
      (fun i => (Promise.points ps).count i) (fun i _ => (unroll ps i).1)
    have b := Nat.le_trans r (DirectSum.disjoint _ _ d)
    rw [Promise.count] at b
    have u := thin d z
    unfold Light at u
    refine ⟨0,.stop,?_⟩
    unfold packed
    omega

#print axioms compress
end Classes
end Envelope

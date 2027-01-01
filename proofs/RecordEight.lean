import RecordScarce
namespace CutModel
namespace Alignment
open Records

theorem eight (t : Word) (e : profile t 2 (-1) 1) : 8≤t.length := by
  have i := scarce t
  have j := fit t (text false false)
  change score t (text false false)≤3 at j
  simp only [profile] at e
  have x : score t (text false false)=3 := by omega
  have y : score t (text true true)=5 := by omega
  have a : List.Sublist [some 0,some 4,some 1] t := (exact t (text false false)).mp x
  have g : List.Sublist [some 4,some 1] t := (by decide : List.Sublist
    [some 4,some 1] (text false false)).trans a
  let p : Letter → Bool := fun c => !retain c
  have u : 2≤(t.filter p).length := (a.filter p).length_le
  have f (xs : Word) : (xs.filter p).length+(xs.filter retain).length=xs.length := by
    unfold p
    induction xs with
    | nil => rfl
    | cons x xs ih => cases b : retain x <;> simp [b] <;> omega
  have m := f t
  obtain ⟨z,⟨d,b⟩,s⟩ := achieve t (text true true)
  have r := d.filter retain
  have w : z.filter retain=z := by
    apply List.filter_eq_self.mpr
    intro c h
    have := b.subset h
    change c∈[some 2,none,none,some 4,some 3,none,none] at this
    simp only [List.mem_cons,List.not_mem_nil,or_false] at this
    rcases this with rfl|rfl|rfl|rfl|rfl|rfl|rfl <;> rfl
  rw [w] at r
  by_cases n : 8≤t.length
  · exact n
  have zt := r.eq_of_length (by have := r.length_le;omega)
  cases z with
  | nil => simp at s;omega
  | cons c v =>
    have c1 := starts c v b (by omega)
    have c2 := before t c v zt.symm (by rcases c1 with rfl|rfl <;> decide) g
    have c3 : List.Sublist [c,some 4,some 1] (text true false) := by
      rcases c1 with rfl|rfl <;> decide
    have c4 := bound _ _ _ ⟨c2,c3⟩
    change 3≤score t (text true false) at c4
    omega

#print axioms eight
end Alignment
end CutModel

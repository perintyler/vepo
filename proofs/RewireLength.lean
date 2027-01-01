import RewireSteps
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

variable {P : Graph → Prop}

theorem outgoing (h : Book I E M B L) (s : Spine I M B L i j) : i<B*L := by
  have aux (x a : Nat) (p : x<B) (t : a<L) : slot B x a < B*L := by
    have v := Nat.mul_le_mul_left B (show a+1≤L from t)
    rw [Nat.mul_succ] at v
    unfold slot
    omega
  cases s with
  | next v t => exact aux _ _ (h.box.1 _ v) t
  | exit m => exact aux _ _ (boundedMark h.box ((h.marks _ _ _).mp m)).2.1 (h.limit _ _ _ m)

theorem countSpine (h : Book I E M B L)
    (admitGraph : ∀ G, Sub G (union E (Spine I M B L)) → P G) :
    Steps I (pool B L) P E (Spine I M B L) (pool B L) := by
  let U := union E (Spine I M B L)
  have inc : Sub E U := fun _ _ t => Or.inl t
  have sup : Sub (Spine I M B L) U := fun _ _ t => Or.inr t
  have g := spineBox h
  have b : Box I U (pool B L) := by
    refine ⟨g.1,?_⟩
    rintro i j (t|t)
    · have := h.box.2 i j t
      unfold pool
      omega
    exact g.2 _ _ t
  have v := invariant h (.inr (fun _ _ t => t)) sup
  have old : ∀ i j, U i j → B*L≤i → E i j := by
    rintro i j (t|t) z
    · exact t
    have := outgoing h t
    omega
  have canon : ∀ i j, U i j → B≤i → Spine I M B L i j := by
    rintro i j (t|t) z
    · have := (h.box.2 _ _ t).1
      omega
    exact t
  rw [show pool B L=B*L+B from Nat.add_comm _ _]
  refine .join (countSweep inc (B:=B*L+B) (by rw [Nat.add_comm];exact b) old (fun G r s => ⟨admitGraph G s,invariant h (.inl r) s⟩))
    (turn (countSweep sup (B:=B*L+B) (by rw [Nat.add_comm];exact b) canon ?_))
  intro G r s
  refine ⟨admitGraph G s,?_⟩
  have u := invariant h (.inr r) s
  exact fun w o l i j => (v w o l i j).symm.trans (u w o l i j)


#print axioms countSpine
end Rewire
end Envelope

import RewireSweep
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

variable {P : Graph → Prop}

theorem toSpine (h : Book I E M B L)
    (admitGraph : ∀ G, Sub G (union E (Spine I M B L)) → P G) :
    Track I (pool B L) P E (Spine I M B L) := by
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
  refine .join (sweep inc b (fun G r s => ⟨admitGraph G s,invariant h (.inl r) s⟩))
    (reverse (sweep sup b ?_))
  intro G r s
  refine ⟨admitGraph G s,?_⟩
  have u := invariant h (.inr r) s
  exact fun w o l i j => (v w o l i j).symm.trans (u w o l i j)

theorem chainPure (h : Chain I E F) : Pure I (row I E) (row I F) := by
  induction h with
  | refl => exact fun _ _ _ _ _ => Iff.rfl
  | step _ p => exact p
  | join _ _ a b => exact fun w o l i j => (a w o l i j).trans (b w o l i j)

theorem backward (h : Chain I E F) : Chain I F E := by
  induction h with
  | refl => exact .refl _
  | step o p => exact .step (fun _ h _ => (o _ h _).symm) (fun w t l i j => (p w t l i j).symm)
  | join _ _ a b => exact .join b a

theorem carry (h : Chain I E F) (m : Marks I E i j n) : Marks I F i j n := by
  obtain ⟨⟨w,o,⟨l,k,t⟩,u⟩,v⟩ := m
  obtain ⟨a,b⟩ := preserve h o l t u v
  exact ⟨⟨w,o,⟨l,k,a⟩,u⟩,b⟩

theorem sameMarks (h : Chain I E F) : Marks I E=Marks I F := by
  funext i j n
  exact propext ⟨carry h,carry (backward h)⟩

theorem commonBook (a : Box I E B) (b : Box I F B) (s : Marks I E=Marks I F) :
    ∃ L, Book I E (Marks I E) B L ∧ Book I F (Marks I E) B L := by
  obtain ⟨l,p⟩ := finiteBound (Marks I E)
    (fun _ _ _ _ v w => Nat.le_antisymm (v.2.2 _ w.2.1) (w.2.2 _ v.2.1)) B
  have t (i j n) (h : Marks I E i j n) : n≤l := by
    obtain ⟨_,x,y⟩ := boundedMark a h
    exact p i x j y n h
  exact ⟨l,⟨a,fun _ _ _ => Iff.rfl,t⟩,⟨b,by rw [s];simp,t⟩⟩

#print axioms sameMarks
#print axioms commonBook
end Rewire
end Envelope

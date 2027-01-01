import EmitExact
namespace Envelope
namespace EmitGraph
open AuditWalk Leaves
variable {es gs lo hi : Edges} {ids w : Word} {E : Extension} {x y z n c a K T B s : Nat} {H : Row}

theorem separated (p : Prints E gs) (l : Legal (visible ids) E)
    (b : Separate (visible ids) (expose ids es) E) :
    Matches ids es E gs ↔ ∀ x, E.fresh x → ∀ y, (x,y)∈es → y∈E.parents x := by
  rw [matchesLaw p]
  constructor
  · exact fun t x u => t.2.1 x u (fun i => b.1 x i u)
  intro a
  obtain ⟨_,rank,r⟩ := l
  exact ⟨fun x u _ y m => (r x u y m).imp_right And.left,fun x u _ => a x u,
    fun i j x n w f => False.elim ((b.2 i x n ⟨j,w⟩).2 f)⟩

theorem sums (a : Matches ids es E gs) (o : Over (Vis (visible ids) E) w) :
    Sum (Walk (es++gs)) w c n ↔ Sum (Path E (expose ids es)) w c n := by
  induction w generalizing n with
  | nil => exact Iff.rfl
  | cons x w ih =>
    simp only [Sum,a x (o _ List.mem_cons_self),ih (fun i m => o _ (List.mem_cons_of_mem _ m))]

theorem exactScore (a : Matches ids es E gs) (o : Over (Vis (visible ids) E) w) :
    Exact (Walk (es++gs)) (Path E (expose ids es)) w := by
  intro y k
  simp only [Best,sums a o]

theorem sameMaxima (a : Matches ids es E gs) (o : Over (Vis (visible ids) E) w) :
    maxima (Walk (es++gs)) w=maxima (Path E (expose ids es)) w := by
  classical
  unfold maxima
  apply List.filter_congr
  intro y _
  apply Bool.eq_iff_iff.mpr
  rw [decide_eq_true_eq,decide_eq_true_eq]
  apply forall_congr'
  intro x
  apply forall_congr'
  intro i
  simp only [Reach,a x (o x i)]

#print axioms separated
#print axioms exactScore
#print axioms sameMaxima
end EmitGraph
end Envelope

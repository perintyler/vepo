import AttachQuery
namespace Envelope
namespace Attached
open Prune Leaves
variable {I : Nat → Prop} {H G : Row} {B s a x y c n k m T : Nat} {w : Word} {E : Extension}

variable {R : FilterWord} {A : Ask I B → Prop}

def Covers (A : Ask I B → Prop) (H : Row) :=
  ∀ a w c n, I a → Over I w → w≠[] → Best H (a::w) c n →
    ∃ q, A q ∧ Slice a w n c q

def TestsOn (R : FilterWord) (A : Ask I B → Prop) (H G : Row) :=
  ∀ q, A q → (answer R H q ↔ answer R G q)

theorem upper (h : Bound I H B) (g : Bound I G B) (u : Keeps R)
    (l : Covers A H) (p : TestsOn R A H G) (ia : I a) (o : Over I w) (ne : w≠[])
    (z : Best H (a::w) c n) : ∃ m, Best G (a::w) c m ∧ m≤n := by
  obtain ⟨q,t,y⟩ := l a w c n ia o ne z
  exact (sliceAnswer g u y).mp ((p q t).mp ((sliceAnswer h u y).mpr ⟨n,z,Nat.le_refl _⟩))

theorem recover (h : Bound I H B) (g : Bound I G B) (u : Keeps R)
    (l : Covers A H) (r : Covers A G) (p : TestsOn R A H G)
    (ia : I a) (o : Over I w) (ne : w≠[]) (z : Best H (a::w) c n) :
    Best G (a::w) c n := by
  obtain ⟨m,t,b⟩ := upper h g u l p ia o ne z
  obtain ⟨k,v,d⟩ := upper g h u r (fun q a => (p q a).symm) ia o ne t
  have := (unique z v).2
  rwa [show n=m by omega]

theorem partialLaw (h : Bound I H B) (g : Bound I G B) (u : Keeps R)
    (l : Covers A H) (r : Covers A G) : TestsOn R A H G ↔ Pure I H G := by
  constructor
  · intro p v o len c n
    cases v with
    | nil => simp at len
    | cons a w =>
      have ia := o a List.mem_cons_self
      have ow : Over I w := fun x t => o x (List.mem_cons_of_mem _ t)
      have ne : w≠[] := by intro e;simp [e] at len
      exact ⟨recover h g u l r p ia ow ne,
        recover g h u r l (fun q t => (p q t).symm) ia ow ne⟩
  exact fun p q _ => ofPure h g u p q

theorem allCover (h : Bound I H B) : Covers (I:=I) (B:=B) (fun _ => True) H := by
  intro a w c n ia o ne win
  obtain ⟨_,_,p,_,_⟩ := win.1
  obtain ⟨q,_,eq⟩ := query h ia o ne (h.row _ _ _ p).2 n B (Nat.le_refl _)
  exact ⟨q,trivial,eq⟩

theorem law (h : Bound I H B) (g : Bound I G B) (u : Keeps R) :
    (∀ q : Ask I B, answer R H q ↔ answer R G q) ↔ Pure I H G := by
  simpa [TestsOn] using partialLaw h g u (allCover h) (allCover g)

theorem general (h : Bound I H B) (g : Bound I G B) (u : Keeps R) :
    Substitutable I H G ↔ ReachEq I H G ∧ ∀ q : Ask I B, answer R H q ↔ answer R G q := by
  rw [law h g u,Duel.history h g]

theorem diagonal (h : Bound I H B) (g : Bound I G B) (u : Keeps R)
    (rh : UnitRows I H) (rg : UnitRows I G) :
    Substitutable I H G ↔ ∀ q : Ask I B, answer R H q ↔ answer R G q := by
  rw [law h g u,full h g rh rg]

#print axioms partialLaw
#print axioms general
#print axioms diagonal
end Attached
end Envelope

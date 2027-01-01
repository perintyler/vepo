import AttachLeaves
namespace Envelope
namespace Attached
open Prune Leaves
variable {I : Nat → Prop} {H G : Row} {B s a x y c n k m T : Nat} {w : Word} {E : Extension}

theorem stranded (h : Bound I H B) (l : Late B E) (f : fringe E y)
    (p : Path E H x y n) : x=y := by
  induction p with
  | old t => exact False.elim ((sep h l).2 _ _ _ t |>.2 f.1)
  | self _ => rfl
  | step a b _ ih => exact False.elim (f.2 _ a (ih f ▸ b))

theorem fixed (h : Bound I H B) (u : Allowed I B E w) : maxima (Path E H) w=w := by
  classical
  unfold maxima
  rw [noDup u.once]
  apply List.filter_eq_self.mpr
  intro y m
  apply decide_eq_true
  rintro x _ ne ⟨_,p⟩
  exact ne (stranded h u.late (u.tips _ m) p)

structure Ask (I : Nat → Prop) (B : Nat) where
  extension : Extension
  word : Word
  good : Allowed I B extension word
  target : Nat
  small : target<B

abbrev FilterWord := Row → Word → Word

def Keeps (R : FilterWord) := ∀ H w, maxima H w=w → R H w=w

def answer (R : FilterWord) (H : Row) (q : Ask I B) :=
  let J := Path q.extension H
  Picks J (R J q.word) q.target

variable {R : FilterWord}
theorem raw : Keeps (fun _ w => w) := fun _ _ _ => rfl

theorem reduced : Keeps maxima := fun _ _ e => e

theorem inspect (h : Bound I H B) (u : Keeps R) (q : Ask I B) :
    answer R H q ↔ Picks (Path q.extension H) q.word q.target := by
  simp only [answer,u _ _ (fixed h q.good)]

theorem ofPure (h : Bound I H B) (g : Bound I G B) (u : Keeps R) (p : Pure I H G)
    (q : Ask I B) : answer R H q ↔ answer R G q := by
  rw [inspect h u,inspect g u]
  exact (equivalence h g).mpr p _ q.good.legal (sep h q.good.late) (sep g q.good.late)
    _ (fun _ m => Or.inr (q.good.tips _ m).1) _

#print axioms ofPure
end Attached
end Envelope

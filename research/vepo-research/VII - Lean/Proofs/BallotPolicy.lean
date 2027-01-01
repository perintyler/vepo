import Ballot
namespace Envelope
namespace Ballot
open Prune Leaves Attached Routed
variable {I : Nat → Prop} {H G : Row} {B K s a x y z c n k m T : Nat} {w : Word} {E : Extension}

abbrev Policy (I : Nat → Prop) (B : Nat) :=
  ∀ q : Valid I B, Rule B q.val.target

def sees (p : Policy I B) (H : Row) (q : Valid I B) :=
  Chooses (p q) (Path q.val.extension H) q.val.word

def agrees (p t : Policy I B) (H G : Row) :=
  ∀ q, sees p H q ↔ sees t G q

def Compatible (p t : Policy I B) (H : Row) :=
  ∀ (q : Valid I B) n, Best (Path q.val.extension H) q.val.word q.val.target n →
    (Tie (p q) (Path q.val.extension H) q.val.word n ↔
     Tie (t q) (Path q.val.extension H) q.val.word n)

theorem highSum (h : Bound I H B) (l : Late B E) (b : B≤c)
    (p : Sum (Path E H) w c n) : Sum (Path E G) w c n := by
  by_cases v : E.fresh c
  · exact freshSum (sep h l) v p
  cases w with
  | nil => exact p
  | cons a w =>
    obtain ⟨u,_,_,o,len,_,t,_⟩ := splitSum (sep h l) v p
    cases u with
    | nil => simp at len
    | cons x xs =>
      obtain ⟨_,_,e,_,_⟩ := t
      have := (h.row _ _ _ e).2;omega

theorem sameTie (h : Bound I H B) (g : Bound I G B) (l : Late B E) (r : Rule B c) :
    Tie r (Path E H) w n ↔ Tie r (Path E G) w n :=
  ⟨fun u d b t => u d b (highSum g l b t),fun u d b t => u d b (highSum h l b t)⟩

theorem agreement (h : Bound I H B) (g : Bound I G B) (p t : Policy I B) (e : Pure I H G) :
    agrees p t H G ↔ Compatible p t H := by
  apply forall_congr'
  intro q
  have l := q.val.good.late
  have u := extend (sep h l) (sep g l) e q.val.good.many
  unfold sees
  rw [boundary q.val.small u]
  exact forall_congr' fun _ => imp_congr_right fun _ =>
    iff_congr Iff.rfl (sameTie g h l _)

#print axioms agreement
end Ballot
end Envelope

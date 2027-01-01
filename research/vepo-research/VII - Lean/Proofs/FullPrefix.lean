import Survival
namespace Envelope
namespace Prefix
open Copies MaxKey
variable {H : Row} {I : Nat → Prop} {E : Extension} {u v w : Word} {B : Nat}

theorem incremental (s : Separate I H E) (o : Over I u) (r : Strict H I)
    (a : Over (fun x => I x ∨ E.fresh x) w) :
    maxima (Path E H) (u++w) = maxima (Path E H) (maxima H u++w) := by
  let f := keep (Path E H) (u++w)
  let g := keep (Path E H) (maxima H u++w)
  have eq : (maxima H u++w).filter g = (maxima H u++w).filter f := by
    apply List.filter_congr
    intro y m
    have vis : I y ∨ E.fresh y := by
      rcases List.mem_append.mp m with l|l
      · exact .inl (o y ((members (show Class H I (maxima H u) u from ⟨o,rfl⟩)).subset l))
      exact a y l
    rw [Bool.eq_iff_iff,keeps,keeps]
    have cut (v : Word) : Survives (Path E H) (v++w) y ↔
        Survives (Path E H) v y ∧ Survives (Path E H) w y := by
      simp [Survives];grind
    rw [cut,cut,survives s o r vis]
  rw [maxForm,maxForm,eq,List.filter_append,List.filter_append]
  have cut (x y : Word) : (x++y).eraseDups = (x.eraseDups++y).eraseDups := by
    rw [List.eraseDups_append,List.eraseDups_append,Leaves.noDup (Arms.distinct _)]
    have h : y.removeAll x = y.removeAll x.eraseDups := by
      simp [List.removeAll]
    rw [h]
  rw [cut,cut (maxima H u |>.filter f),noRemoved s o w]

def Full (H : Row) (I : Nat → Prop) (u v : Word) (ok : Extension → Prop) :=
  ∀ E, Legal I E → Separate I H E → ok E → ∀ w, Over (fun x => I x ∨ E.fresh x) w →
    answer (Path E H) (u++w) = answer (Path E H) (v++w)

theorem rawOfFull {ok} (t : Full H I u v ok) : Raw H I u v ok := by
  intro E l s z w a c
  have eq : Picks (Path E H) (u++w) = Picks (Path E H) (v++w) :=
    congrArg (fun y => y.2.1) (t E l s z w a)
  rw [eq]

theorem fullLaw {ok : Extension → Prop}
    (allowed : ∀ E, Small 2 E → ok E)
    (h : Bound I H B) (r : UnitRows I H) (s : Strict H I)
    (a : Over I u) (b : Over I v) (l : 2 ≤ u.length) (g : 2 ≤ v.length)
    (vis : ∀ x, Common H u x → I x) (see : ∀ x, Common H v x → I x) :
    Full H I u v ok ↔ maxima H u = maxima H v ∧ Relative H u v := by
  constructor
  · intro t
    have p := emptyLegal (n:=2) I
    have eq := t empty p.1 (emptyApart h) (allowed _ p.2) [] (by simp [Over])
    rw [bare,List.append_nil,List.append_nil] at eq
    exact ⟨congrArg Prod.fst eq,recover h r a b l g vis see
      (fun E y z m => rawOfFull t E y z (allowed E m))⟩
  rintro ⟨e,f⟩ E y z m w o
  have mx := incremental z a s o
  rw [e,← incremental z b s o] at mx
  have eq : Picks (Path E H) (u++w) = Picks (Path E H) (v++w) :=
    funext fun c => propext (sufficient a b l g f ok E y z m w o c)
  unfold answer
  rw [mx,eq]

#print axioms incremental
#print axioms fullLaw
end Prefix
end Envelope

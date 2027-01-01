import FullPrefix
namespace Envelope
namespace Prefix
open Copies MaxKey
variable {H : Row} {I : Nat → Prop} {u v w : Word} {B c : Nat}

open Classical in
noncomputable def minimum (H : Row) (u : Word) :=
  if h : ∃ n, ∃ c, Common H u c ∧ cost H u c=n then (least h).choose else 0

open Classical in
noncomputable def column (H : Row) (u : Word) (c : Nat) :=
  if Common H u c then some (cost H u c - minimum H u) else none

noncomputable def key (H : Row) (u : Word) := (maxima H u, column H u)

theorem minimumAt (p : Common H u c) :
    minimum H u ≤ cost H u c ∧ ∃ i, Common H u i ∧ cost H u i = minimum H u := by
  have h : ∃ n, ∃ i, Common H u i ∧ cost H u i=n := ⟨_,c,p,rfl⟩
  unfold minimum
  rw [dite_eq_left h]
  have a := (least h).choose_spec
  exact ⟨a.2 _ ⟨_,p,rfl⟩,a.1⟩

theorem columnLaw : column H u = column H v ↔ Relative H u v := by
  classical
  constructor
  · intro eq
    have same (c : Nat) : Common H u c ↔ Common H v c := by
      have e := congrFun eq c
      by_cases a : Common H u c <;> by_cases b : Common H v c <;>
        simp [column,a,b] at *
    refine ⟨same,?_⟩
    have delta (i : Nat) (a : Common H u i) :
        cost H u i + minimum H v = cost H v i + minimum H u := by
      have b := (same i).mp a
      have e := congrFun eq i
      simp [column,a,b] at e
      have := (minimumAt a).1
      have := (minimumAt b).1
      omega
    intro i j a b
    have := delta i a
    have := delta j b
    omega
  intro r
  funext c
  by_cases a : Common H u c
  · have b := (r.1 c).mp a
    obtain ⟨_,i,t,x⟩ := minimumAt a
    obtain ⟨_,j,p,y⟩ := minimumAt b
    have e := r.2 c i a t
    have h := r.2 c j a ((r.1 _).mpr p)
    have := (minimumAt ((r.1 _).mp t)).1
    have := (minimumAt ((r.1 _).mpr p)).1
    simp [column,a,b]
    omega
  simp [column,a,mt (r.1 _).mpr a]

theorem keyLaw {ok : Extension → Prop}
    (allow : ∀ E, Small 2 E → ok E)
    (h : Bound I H B) (r : UnitRows I H) (s : Strict H I)
    (a : Over I u) (b : Over I v) (l : 2 ≤ u.length) (g : 2 ≤ v.length)
    (vis : ∀ x, Common H u x → I x) (see : ∀ x, Common H v x → I x) :
    Full H I u v ok ↔ key H u = key H v := by
  rw [fullLaw allow h r s a b l g vis see]
  simp only [key,Prod.mk.injEq,columnLaw]

theorem current {E : Extension} (s : Strict H I) (sep : Separate I H E)
    (a : Over I u) (b : Over I v) (e : key H u = key H v)
    (o : Over (fun x => I x ∨ E.fresh x) w) :
    key (Path E H) (u++w) = key (Path E H) (v++w) := by
  simp only [key,Prod.mk.injEq,columnLaw] at e ⊢
  exact ⟨by rw [incremental sep a s o,incremental sep b s o,e.1],
    right (lift sep a b e.2) w⟩

#print axioms keyLaw
#print axioms current
end Prefix
end Envelope

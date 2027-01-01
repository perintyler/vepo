import ComponentLaw
namespace Envelope
namespace Competition
open Prefix MaxKey Copies Residual
variable {H : Row} {I : Nat → Prop} {u v w z : Word} {i j m n B : Nat}

def Center (H : Row) (I : Nat → Prop) (u : Word) (i : Nat) :=
  Live H I u i ∧ label (Edge H I u) i = i

theorem central (p : Live H I u i) :
    Center H I u (label (Edge H I u) i) := by
  have aux {j : Nat} (h : Link (Edge H I u) i j) :
      Live H I u j ∧ label (Edge H I u) i = label (Edge H I u) j := by
    induction h with
    | same => exact ⟨p,rfl⟩
    | step _ e ih => exact ⟨reaches (And.intro e.2 e.1),(ih p).2.trans (labels e)⟩
  obtain ⟨a,b⟩ := aux (j:=label (Edge H I u) i) (leastLink _ _).choose_spec.1
  exact ⟨a,b.symm⟩

theorem upgrade (a : Over I u) (b : Over I v) (l : 2 ≤ u.length) (g : 2 ≤ v.length)
    (t : OldOnly H I u v) :
    Match H I u v ↔ ∀ i j, Center H I u i → Center H I u j → EqualAt H u v i j := by
  have h := (exactLaw a b l g).mp t
  refine ⟨fun e i j p q => e.2 i j p.1 q.1,fun gaps => ⟨h.1,?_⟩⟩
  intro i j p q
  have e := gaps _ _ (central p) (central q)
  have y := (contents (canonical a b l g t) p).2.2
  have z := (contents (canonical a b l g t) q).2.2
  unfold EqualAt at *
  omega

theorem connected (a : Over I u) (b : Over I v) (l : 2 ≤ u.length) (g : 2 ≤ v.length)
    (t : OldOnly H I u v)
    (h : ∀ i j, Live H I u i → Live H I u j → Link (Edge H I u) i j) :
    Match H I u v :=
  let r := (exactLaw a b l g).mp t
  ⟨r.1,fun i j p q => uniform r (h i j p q)⟩

theorem complete (a : Over I u) (b : Over I v) (l : 2 ≤ u.length) (g : 2 ≤ v.length)
    (t : OldOnly H I u v)
    (h : ∀ i, Live H I u i → ∀ x, I x → Reach H x i) :
    Match H I u v := by
  apply connected a b l g t
  intro i j p q
  apply Link.step (.same _)
  obtain ⟨w,o,k⟩ := p
  obtain ⟨z,r,y⟩ := q
  exact ⟨⟨w,o,k,fun x m => h j ⟨z,r,y⟩ x (overAppend a o x m)⟩,
    ⟨z,r,y,fun x m => h i ⟨w,o,k⟩ x (overAppend a r x m)⟩⟩

theorem allSeen (a : Over I u) (b : Over I v) (l : 2 ≤ u.length) (g : 2 ≤ v.length)
    (t : OldOnly H I u v) (h : ∀ x, I x → x ∈ u ∨ x ∈ v) :
    Match H I u v := by
  apply complete a b l g t
  intro i p x ix
  exact (h x ix).elim (feasible p x) (feasible (((exactLaw a b l g).mp t).1 i |>.mp p) x)

#print axioms upgrade
#print axioms connected
#print axioms allSeen
end Competition
end Envelope

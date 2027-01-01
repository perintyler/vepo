import FaceSupport
namespace Envelope
namespace Competition
open Prefix MaxKey Copies Residual
variable {H : Row} {I : Nat → Prop} {u v w z : Word} {i j m n B : Nat}

abbrev Graph := Nat → Nat → Prop

inductive Link (E : Graph) : Graph
  | same (x) : Link E x x
  | step {x y z} : Link E x y → E y z → Link E x z

variable {E : Graph} {k : Nat}

theorem chainLink (a : Link E i j) (b : Link E j k) : Link E i k := by
  induction b with
  | same => exact a
  | step _ e ih => exact .step (ih a) e

theorem uniform (h : Compatible H I u v) (p : Link (Edge H I u) i j) :
    EqualAt H u v i j := by
  induction p with
  | same => unfold EqualAt;omega
  | step _ e ih => exact equalTrans ih (h.2 _ _ (.inl e))

theorem leastLink (E : Graph) (i : Nat) :
    ∃ c, Link E i c ∧ ∀ d, Link E i d → c ≤ d :=
  least ⟨i,Link.same i⟩

noncomputable def label (E : Graph) (i : Nat) := (leastLink E i).choose

theorem labels (e : Edge H I u i j) :
    label (Edge H I u) i = label (Edge H I u) j := by
  have a := (leastLink (Edge H I u) i).choose_spec
  have b := (leastLink (Edge H I u) j).choose_spec
  exact Nat.le_antisymm (a.2 _ (chainLink (.step (.same _) e) b.1))
    (b.2 _ (chainLink (.step (.same _) ⟨e.2,e.1⟩) a.1))

open Classical in
noncomputable def key (H : Row) (I : Nat → Prop) (u : Word) (i : Nat) :
    Option (Nat × Int) :=
  if Live H I u i then
    let z := label (Edge H I u) i
    some (z, (cost H u i : Int) - cost H u z)
  else none

theorem canonical (a : Over I u) (b : Over I v) (l : 2 ≤ u.length) (g : 2 ≤ v.length)
    (t : OldOnly H I u v) : key H I u = key H I v := by
  have h := (exactLaw a b l g).mp t
  have r : OldOnly H I v u := fun w o c => (t w o c).symm
  have eq : Edge H I u = Edge H I v :=
    funext fun _ => funext fun _ => propext ⟨sameEdge t,sameEdge r⟩
  funext i
  have e : EqualAt H u v i (label (Edge H I u) i) :=
    uniform h (leastLink (Edge H I u) i).choose_spec.1
  unfold EqualAt at e
  by_cases y : Live H I u i
  · simp [key,y,(h.1 i).mp y,← eq]
    omega
  simp [key,y,mt (h.1 i).mpr y]

#print axioms uniform
#print axioms canonical
end Competition
end Envelope

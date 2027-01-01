import Divergence
namespace Siblings
variable {V E I A O X : Type}

open Trace
variable {g : Graph V E} {s t : V} {r : Nat} {es : List E} {w : E → Nat}

theorem exactMin : Attained w r es ↔ Safe w r es ∧ ¬Safe w (r+1) es := by
  constructor
  · rintro ⟨a,e,b,h⟩
    exact ⟨a,fun z => by have := z e b; omega⟩
  · rintro ⟨p,q⟩
    refine ⟨p,?_⟩
    apply Classical.byContradiction
    intro no
    apply q
    intro e m
    have l := p e m
    have d : w e≠r := fun u => no ⟨e,m,u⟩
    omega

variable {paint : Paint E I A} {x y : Input I A} {m : Observer I A Bool O}

theorem first (h : Spells paint es y) (p : r<(log x m).length) :
    Attained (colors paint x m) r es ↔ common (log x m) (log y m)=r := by
  rw [exactMin,threshold h m r (Nat.le_of_lt p),threshold h m (r+1) p]
  omega

structure Model (g : Graph V E) (s t : V) (paint : Paint E I A)
    (D : X → Prop) (word : X → Input I A) : Prop where
  complete : ∀ z, D z → ∃ es, Walk g s es t ∧ Spells paint es (word z)
  sound : ∀ es, Walk g s es t → ∃ z, D z ∧ Spells paint es (word z)

variable {D : X → Prop} {word : X → Input I A}

theorem sibling (h : Model g s t paint D word) (p : r<(log x m).length) :
    Visible g s t (colors paint x m) r ↔
    ∃ z, D z ∧ common (log x m) (log (word z) m)=r := by
  rw [← bottleneck]
  constructor
  · rintro ⟨es,a,b⟩
    obtain ⟨z,u,v⟩ := h.sound es a
    exact ⟨_,u,(first v p).mp b⟩
  · rintro ⟨z,a,b⟩
    obtain ⟨es,u,v⟩ := h.complete z a
    exact ⟨_,u,(first v p).mpr b⟩

def Meets (v : Option Nat) (r : Nat) := ∃ k, v=some k ∧ r≤k
def Cross (g : Graph V E) (w : E → Nat) (l h : V → Option Nat) (r : Nat) :=
  ∃ u v e, g.edge u e v ∧ w e=r ∧ Meets (l u) r ∧ Meets (h v) r

theorem lookup {q : Nat} {l h : V → Option Nat}
    (a : ∀ u, Opt g s u w q (l u)) (b : ∀ v, Opt g v t w q (h v)) (p : r≤q) :
    Cross g w l h r ↔ Visible g s t w r := by
  have left (u) : Meets (l u) r ↔ Possible g s u w r := ((a u).2 r p).symm
  have right (v) : Meets (h v) r ↔ Possible g v t w r := ((b v).2 r p).symm
  simp only [Cross,Visible,left,right]

theorem onePass (u : Model g s t paint D word) (x : Input I A) (m : Observer I A Bool O) :
    let w := colors paint x m
    let q := (log x m).length
    ∃ l h, (∀ v, Opt g s v w q (l v)) ∧ (∀ v, Opt g v t w q (h v)) ∧
      ∀ r<q, Cross g w l h r ↔ ∃ z, D z ∧ common (log x m) (log (word z) m)=r := by
  intro w q
  have a := Classical.axiomOfChoice (fun v => optimum g s v w q)
  have b := Classical.axiomOfChoice (fun v => optimum g v t w q)
  obtain ⟨l,d⟩ := a
  obtain ⟨h,e⟩ := b
  exact ⟨l,h,d,e,fun r p => (lookup d e (Nat.le_of_lt p)).trans (sibling u p)⟩
#print axioms onePass
end Siblings

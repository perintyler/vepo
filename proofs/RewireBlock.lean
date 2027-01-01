import RewireHistory
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
namespace Example
variable {u v : Bool}

theorem wins : Best (graph false) [3,4] 0 6 := by
  have y := Atomic.pairAnswer (ids:=[3,4]) (x:=4) (by simp) (by simp) (by decide)
  have g (c n : Nat) := restricted (u:=false) (w:=[3,4]) (c:=c) (n:=n) (by simp) (by simp)
  exact ⟨(g _ _).mpr y.1,fun c n p => y.2 c n ((g _ _).mp p)⟩

theorem blocked : ¬Chain vis (arc false) (arc true) := by
  intro h
  have g : Near (arc true) 3 0 3 :=
    (preserve h (fun _ p => p) (by simp) wins (by simp) (near false)).2
  have u := g.2 2 (near true).1
  omega

theorem two : Substitutable vis (graph false) (graph true) ∧
    (∀ x, x≠3 → x≠4 → ∀ y, arc false x y ↔ arc true x y) ∧
    ¬Chain vis (arc false) (arc true) := by
  refine ⟨equal,fun x p q y => ?_,blocked⟩
  simp only [arc,fixed x p q]

#print axioms two
end Example
end Rewire
end Envelope

import Redirect
namespace Envelope
namespace Pending
variable {K G H : Edge} {I U : Nat → Prop} {x y d z a b n m : Nat} {w : Word}

theorem incumbent (H : Row) (w : Word) : ∃ d, ∀ j, Picks H w j → j=d := by
  by_cases a : ∃ j, Picks H w j
  · obtain ⟨j,_,_,s⟩ := a
    exact ⟨j,fun _ ⟨_,_,t⟩ => (unique t s).1⟩
  exact ⟨0,fun j r => False.elim (a ⟨j,r⟩)⟩

theorem namedWitness (p : Partial I U K) (e : Terminal K U) (i : Over I w) (out : ¬I x)
    (win : Picks (Walk (star K U x)) w x) :
    ∃ z, U z ∧ Picks (Walk (star K U z)) w z ∧ ¬Picks (Walk K) w z := by
  obtain ⟨l,n,s,h⟩ := win
  have low : ∀ y m, Sum (Walk K) w y m → n≤m := by
    intro y m r
    have a := h y m (reroute i (fun _ _ _ t => preserve (legal p x).keep t) r)
    unfold Before at a
    omega
  obtain ⟨d,k⟩ := incumbent (Walk K) w
  rcases redirect p e i out s d with ⟨b,a,r⟩|⟨z,b,ne,u,a,r⟩
  · have := low d b a
    omega
  obtain ⟨v,c,j⟩ := attain a
  by_cases eq : v=z
  · subst v
    exact ⟨z,u,⟨l,c,j⟩,fun t => ne (k z t)⟩
  have q := low v c (reroute i (fun _ _ _ t => unchanged e u eq t) j.1)
  have j' := j.2 z b a
  unfold Before at j'
  omega

theorem namedWord (p : Partial I U K) (e : Terminal K U) (i : Over I w)
    (test : ∀ x, I x → Picks (Walk (star K U x)) w x → Picks (Walk K) w x)
    (c : Completion I U K G) (d : Nat) : Picks (Walk K) w d ↔ Picks (Walk G) w d := by
  obtain ⟨z,out,early⟩ := freshExists p
  refine fixedWord p i out early ?_ c d
  rintro x (a|rfl) h
  · exact test x a h
  obtain ⟨y,u,b,r⟩ := namedWitness p e i out h
  exact False.elim (r (test y (p.pending y u) b))

theorem namedOnly (p : Partial I U K) (e : Terminal K U) (i : Over I w) :
    Certain I U K w ↔ ∀ x, I x → Same (Walk K) (Walk (star K U x)) w := by
  refine ⟨fun h x _ => h _ (legal p x),?_⟩
  intro t G c
  have m := fixedTop p i (fun y a => (t y a).1) c
  refine ⟨m,namedWord p e i (fun x a => ((t x a).2.1 x).mpr) c,?_⟩
  rw [← m]
  have vis : Over I (maxima (Walk K) w) := fun x h => i x (topMem.mp h).1
  refine namedWord p e vis ?_ c
  intro x a
  have h := (t x a).2.2 x
  rw [← (t x a).1] at h
  exact h.mpr

#print axioms namedWitness
#print axioms namedOnly
end Pending
end Envelope

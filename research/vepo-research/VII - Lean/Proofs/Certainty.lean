import FreshSink
namespace Envelope
namespace Pending
variable {K G H : Edge} {I U : Nat → Prop} {x y d z a b n m : Nat} {w : Word}

theorem freshExists (p : Partial I U K) : ∃ z, ¬I z ∧ ∀ y, ¬I y → z≤y := by
  obtain ⟨b,d⟩ := p.finite
  exact least (p:=fun y => ¬I y) ⟨b,fun t => Nat.lt_irrefl _ (d _ t)⟩

theorem fixedWord (p : Partial I U K) (i : Over I w)
    (out : ¬I z) (early : ∀ y, ¬I y → z≤y)
    (test : ∀ x, I x ∨ x=z → Picks (Walk (star K U x)) w x → Picks (Walk K) w x)
    (c : Completion I U K G) (d : Nat) : Picks (Walk K) w d ↔ Picks (Walk G) w d := by
  refine ⟨?_,reflect p i out early test c⟩
  rintro ⟨l,n,b⟩
  have v : Sum (Walk G) w d n := reroute i (fun _ _ _ r => preserve c.keep r) b.1
  obtain ⟨x,m,t⟩ := attain v
  obtain ⟨_,_,q⟩ := reflect p i out early test c (x:=x) ⟨l,m,t⟩
  have eq := (unique b q).1
  exact ⟨l,m,eq.symm ▸ t⟩

def top (G : Edge) (w : Word) (y : Nat) := ∀ x∈w, x≠y → ¬Reach (Walk G) x y

theorem topMem : y∈maxima (Walk G) w ↔ y∈w ∧ top G w y := by
  simp only [maxima,List.mem_filter,List.mem_eraseDups,decide_eq_true_eq,top]

theorem fixedTop (p : Partial I U K) (i : Over I w)
    (test : ∀ y, I y → maxima (Walk K) w=maxima (Walk (star K U y)) w)
    (c : Completion I U K G) : maxima (Walk K) w=maxima (Walk G) w := by
  apply List.filter_congr
  intro y m
  have hy := List.mem_eraseDups.mp m
  apply Bool.eq_iff_iff.mpr
  simp only [decide_eq_true_eq]
  constructor
  · intro a x e ne reach
    have t := topMem.mpr (show y∈w ∧ top K w y from ⟨hy,a⟩)
    rw [test _ (i y hy)] at t
    exact (topMem.mp t).2 x e ne ((possibleReach p (i x e)).mp ⟨_,c,reach⟩)
  · rintro a x e ne ⟨n,r⟩
    exact a x e ne ⟨n,preserve c.keep r⟩

def Certain (I U : Nat → Prop) (K : Edge) (w : Word) :=
  ∀ G, Completion I U K G → Same (Walk K) (Walk G) w

theorem certificate (p : Partial I U K) (i : Over I w)
    (out : ¬I z) (early : ∀ y, ¬I y → z≤y) :
    Certain I U K w ↔ ∀ x, I x ∨ x=z → Same (Walk K) (Walk (star K U x)) w := by
  refine ⟨fun h x _ => h _ (legal p x),?_⟩
  intro test G c
  have m := fixedTop p i (fun y a => (test y (.inl a)).1) c
  refine ⟨m,fixedWord p i out early (fun x a => ((test x a).2.1 x).mpr) c,?_⟩
  rw [← m]
  have vis : Over I (maxima (Walk K) w) := fun x h => i x (topMem.mp h).1
  refine fixedWord p vis out early ?_ c
  intro x a
  have s := test x a
  have h := s.2.2 x
  rw [← s.1] at h
  exact h.mpr

#print axioms fixedTop
#print axioms certificate
end Pending
end Envelope

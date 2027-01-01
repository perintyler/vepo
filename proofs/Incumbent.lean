import NamedOnly
namespace Envelope
namespace Pending
variable {K G H : Edge} {I U : Nat → Prop} {x y d z a b n m : Nat} {w : Word}

def splice (K : Edge) (U : Nat → Prop) (x : Nat) : Row := fun y d m =>
  Walk K y d m ∨ ∃ i a b, Walk K y i a ∧ U i ∧ ¬Reach (Walk K) x i ∧
    Walk K x d b ∧ m=a+1+b

theorem starRows (p : Partial I U K) : splice K U x = Walk (star K U x) := by
  funext y d m
  apply propext
  refine ⟨?_,firstEdge⟩
  rintro (t|⟨_,_,_,r,u,h,l,rfl⟩)
  · exact preserve (legal p x).keep t
  exact chain (chain (preserve (legal p x).keep r) (direct u h)) (preserve (legal p x).keep l)

/-- Against an absent incumbent, even feasibility of x breaks certainty. -/
def defended (K : Edge) (U : Nat → Prop) (w : Word) (x : Nat) :=
  2≤w.length → ∀ n, Sum (splice K U x) w x n →
    ∃ d m, Picks (Walk K) w d ∧ Sum (splice K U x) w d m ∧ Before m d n x

theorem repel (p : Partial I U K) (a : defended K U w x)
    (h : Picks (Walk (star K U x)) w x) : Picks (Walk K) w x := by
  unfold defended at a
  rw [starRows p] at a
  obtain ⟨l,n,r,z⟩ := h
  obtain ⟨d,m,t,s,f⟩ := a l n r
  have b := z d m s
  unfold Before at *
  have : d=x := by omega
  exact this ▸ t

theorem defend (p : Partial I U K)
    (eq : ∀ d, Picks (Walk K) w d ↔ Picks (Walk (star K U x)) w d) :
    defended K U w x := by
  unfold defended
  rw [starRows p]
  intro l n t
  obtain ⟨d,m,r,z⟩ := attain t
  exact ⟨d,m,(eq d).mpr ⟨l,m,r,z⟩,r,z x n t⟩

theorem comparisons (p : Partial I U K) (e : Terminal K U) (i : Over I w) :
    Certain I U K w ↔
      (∀ y, I y → maxima (Walk K) w=maxima (Walk (star K U y)) w) ∧
      (∀ x, I x → defended K U w x) ∧
      (∀ x, I x → defended K U (maxima (Walk K) w) x) := by
  constructor
  · intro h
    have t (x) := h _ (legal p x)
    refine ⟨fun y _ => (t y).1,fun x _ => defend p (t x).2.1,?_⟩
    intro x _
    have q := (t x).2.2
    rw [← (t x).1] at q
    exact defend p q
  · rintro ⟨m,r,s⟩ G c
    have eq := fixedTop p i m c
    refine ⟨eq,namedWord p e i (fun x h => repel p (r x h)) c,?_⟩
    rw [← eq]
    exact namedWord p e (fun x h => i x (topMem.mp h).1)
      (fun x h => repel p (s x h)) c
#print axioms comparisons
end Pending
end Envelope

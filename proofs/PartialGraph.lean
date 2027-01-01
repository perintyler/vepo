import Observer
namespace Envelope
namespace Pending
abbrev Edge := Nat → Nat → Prop

inductive Walk (G : Edge) : Row
  | stay (x) : Walk G x x 0
  | next {x y z n} : G x y → Walk G y z n → Walk G x z (n+1)

def Acyclic (G : Edge) := ∀ x n, Walk G x x (n+1) → False
def FiniteEdges (G : Edge) := ∃ b, ∀ x y, G x y → x<b ∧ y<b

structure Partial (I U : Nat → Prop) (K : Edge) : Prop where
  finite : ∃ b, ∀ x, I x → x<b
  internal : ∀ x y, K x y → I x ∧ I y
  pending : ∀ x, U x → I x
  acyclic : Acyclic K

structure Completion (I U : Nat → Prop) (K G : Edge) : Prop where
  keep : ∀ x y, K x y → G x y
  fixed : ∀ x y, I x → G x y → K x y ∨ U x
  finite : FiniteEdges G
  acyclic : Acyclic G

def star (K : Edge) (U : Nat → Prop) (x : Nat) : Edge := fun i j =>
  K i j ∨ U i ∧ j=x ∧ ¬Reach (Walk K) x i

variable {K G H : Edge} {I U : Nat → Prop} {x y d z a b n m : Nat} {w : Word}

theorem chain (p : Walk G x y n) (q : Walk G y z m) : Walk G x z (n+m) := by
  induction p with
  | stay => simpa using q
  | next e _ ih => rw [Nat.succ_add]; exact .next e (ih q)

theorem preserve (e : ∀ x y, K x y → G x y) (p : Walk K x y n) : Walk G x y n := by
  induction p with
  | stay => exact .stay _
  | next a _ ih => exact .next (e _ _ a) ih

theorem inside (p : Partial I U K) (i : I x) (h : Walk K x y n) : I y := by
  induction h with
  | stay => exact i
  | next e _ ih => exact ih (p.internal _ _ e).2

theorem known (p : Partial I U K) : Completion I U K K := by
  refine ⟨fun _ _ e => e,fun _ _ _ e => Or.inl e,?_,p.acyclic⟩
  obtain ⟨B,h⟩ := p.finite
  exact ⟨B,fun x y e => ⟨h x (p.internal x y e).1,h y (p.internal x y e).2⟩⟩

theorem suffix (r : Reach (Walk K) x y) (p : Walk (star K U x) y d m) : Walk K y d m := by
  induction p with
  | stay => exact .stay _
  | next e _ ih =>
    rcases e with edge|⟨_,_,z⟩
    · obtain ⟨k,h⟩ := r
      exact .next edge (ih ⟨_,chain h (.next edge (.stay _))⟩)
    · exact False.elim (z r)

theorem firstEdge (p : Walk (star K U x) y d m) :
    Walk K y d m ∨ ∃ i a b, Walk K y i a ∧ U i ∧ ¬Reach (Walk K) x i ∧
      Walk K x d b ∧ m=a+1+b := by
  induction p with
  | stay => exact .inl (.stay _)
  | @next y j z t e q ih =>
    rcases e with edge|⟨u,rfl,no⟩
    · rcases ih with k|⟨i,a,b,l,f,r,v,w⟩
      · exact .inl (.next edge k)
      · exact .inr ⟨i,a+1,b,.next edge l,f,r,v,by omega⟩
    · exact .inr ⟨y,0,t,.stay _,u,no,suffix ⟨0,.stay _⟩ q,by omega⟩

theorem legal (p : Partial I U K) (x : Nat) : Completion I U K (star K U x) := by
  refine ⟨fun _ _ e => .inl e,fun _ _ _ e => e.imp_right (fun a => a.1),?_,?_⟩
  · obtain ⟨B,h⟩ := p.finite
    refine ⟨B+x+1,?_⟩
    rintro i j (e|⟨u,rfl,_⟩)
    · have := h i (p.internal i j e).1
      have := h j (p.internal i j e).2
      omega
    · have := h i (p.pending i u); omega
  · intro i k r
    rcases firstEdge r with a|⟨j,l,b,m,_,no,t,_⟩
    · exact p.acyclic i k a
    · exact no ⟨_,chain t m⟩

#print axioms legal
end Pending
end Envelope

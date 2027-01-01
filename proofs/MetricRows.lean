import RewireTriangle
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

namespace Geometry
open Duel.Data
variable {ids : Word} {T U : Winners.Table}

structure Metric (ids : Word) (B : Nat) (T : Winners.Table) : Prop where
  inside : ∀ i∈ids, i<B
  self : ∀ i∈ids, T i i=some 0
  zero : ∀ i∈ids, ∀ j<B, T i j=some 0 → i=j
  tri : ∀ i∈ids, ∀ j∈ids, ∀ k<B, ∀ d n, T i j=some d → T j k=some n →
    ∃ b, T i k=some b ∧ b≤d+n

def Anti (ids : Word) (T : Winners.Table) :=
  ∀ i∈ids, ∀ j∈ids, ∀ d n, T i j=some d → T j i=some n → i=j

theorem necessary (a : ∀ i∈ids, i<B) (h : Planner.Realizes ids B E T) : Metric ids B T := by
  refine ⟨a,fun i p => (h i p i (a i p) 0).mpr ⟨.self _,fun k _ => Nat.zero_le k⟩,?_,?_⟩
  · intro i p j q t
    have := ((h i p j q 0).mp t).1
    cases this
    rfl
  intro i p j q k r d n s t
  obtain ⟨b,v⟩ := nearest (append ((h i p j (a j q) d).mp s).1 ((h j q k r n).mp t).1)
  exact ⟨b,(h i p k r b).mpr v,v.2 _ (append ((h i p j (a j q) d).mp s).1
    ((h j q k r n).mp t).1)⟩

theorem antiOfDAG (a : ∀ i∈ids, i<B) (h : Planner.Realizes ids B E T) (g : DAG E) :
    Anti ids T := by
  intro i p j q d n s t
  have := g _ _ (append ((h i p j (a j q) d).mp s).1 ((h j q i (a i p) n).mp t).1)
  obtain rfl : d=0 := by omega
  exact (necessary a h).zero i p j (a j q) s

def Data (ids : Word) (B : Nat) (T : Winners.Table) (i j d : Nat) :=
  i∈ids ∧ j<B ∧ T i j=some d

def Link (ids : Word) (B : Nat) (T : Winners.Table) (i j d : Nat) :=
  i=j ∨ ∃ k≤d, Data ids B T i j k

theorem compose (h : Metric ids B T) (s : Link ids B T i j a) (t : Link ids B T j c b) :
    Link ids B T i c (a+b) := by
  rcases s with rfl|⟨d,u,p,q,m⟩ <;> rcases t with rfl|⟨n,v,r,w,l⟩
  · exact .inl rfl
  · exact .inr ⟨n,by omega,r,w,l⟩
  · exact .inr ⟨d,by omega,p,q,m⟩
  obtain ⟨k,z,g⟩ := h.tri _ p _ r _ w _ _ m l
  exact .inr ⟨k,by omega,p,w,z⟩

theorem antisymm (h : Anti ids T) (s : Link ids B T i j a) (t : Link ids B T j i b) :
    i=j := by
  rcases s with e|⟨_,_,p,_,m⟩
  · exact e
  rcases t with e|⟨_,_,q,_,l⟩
  · exact e.symm
  exact h _ p _ q _ _ m l

#print axioms necessary
#print axioms antiOfDAG
end Geometry
end Rewire
end Envelope

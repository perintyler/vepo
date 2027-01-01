import MetricMinimal
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

namespace Geometry
open Duel.Data
variable {ids : Word} {T U : Winners.Table}
open Edits
variable {V A C : Winners.Table} {k : Nat} {ds : List Cell}
namespace Width
variable {m r : Nat}

def dropGroup (ids : Word) (T : Winners.Table) (i k : Nat) : Winners.Table :=
  fun x c => if (x,c)∈block ids T i k then none else T x c

theorem dropped (e : dropGroup ids T i k x c=some n) :
    (x,c)∉block ids T i k ∧ T x c=some n := by
  unfold dropGroup at e;split at e <;> simp_all

theorem retained (h : Metric ids B T) (g : Metric ids B U) (p : Held ids T U)
    (s : Lost ids B T U i k) : Held ids T (dropGroup ids T i k) := by
  intro x a c b
  unfold dropGroup
  split
  · rename_i t
    have y := alsoLost h g p s t
    have u := y.2.2.2
    have z := y.2.2.1
    simp [p x a c b,u] at z
  rfl

theorem afterDrop (h : Metric ids B T) (g : Metric ids B U) (p : Held ids T U)
    (s : Minimal ids B T U i k) : Metric ids B (dropGroup ids T i k) := by
  have v := retained h g p s.1
  refine ⟨h.inside,fun x a => (v x a x a).symm.trans (h.self x a),
    fun _ a _ b e => h.zero _ a _ b (dropped e).2,?_⟩
  intro x a y b c z d n e r
  obtain ⟨l,t⟩ := dropped r
  have q := (dropped e).2
  obtain ⟨u,w,o⟩ := h.tri _ a _ b _ z d n q t
  refine ⟨u,?_,o⟩
  unfold dropGroup
  split
  · rename_i mem
    obtain ⟨_,ix,_,f⟩ := member.mp mem
    subst c
    have iy := via h s.1.1 a (h.inside y b) ix (by simp [q])
    have yi := s.2 _ b iy (by simp [t])
    exact False.elim (l (member.mpr ⟨b,iy,yi,rfl⟩))
  exact w

theorem dropData (h : Metric ids B T) (g : Metric ids B U) (p : EquivData ids B T U)
    (s : Lost ids B T U i k) : EquivData ids B T (dropGroup ids T i k) := by
  have stable : Stable ids (List.range B) T (dropGroup ids T i k) := by
    rintro ⟨x,c⟩ u
    change T x c=dropGroup ids T i k x c
    unfold dropGroup
    split
    · rename_i t
      exact (p.2 _ u).trans (alsoLost h g (held h g p) s t).2.2.2
    rfl
  have later : Slows ids (List.range B) T (dropGroup ids T i k) := by
    rintro ⟨x,c⟩ _ d e
    exact ⟨_,(dropped e).2,Nat.le_refl _⟩
  refine ⟨(slowLaw later).mpr ⟨?_,stable⟩,stable⟩
  intro x c a b
  simp [Reach,Duel.Data.row,Duel.Data.restrict,retained h g (held h g p) s x a c b]

#print axioms afterDrop
#print axioms dropData
end Width
end Geometry
end Rewire
end Envelope

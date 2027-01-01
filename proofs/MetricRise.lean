import MetricMix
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

structure Rise (ids : Word) (B : Nat) (T U : Winners.Table) : Prop where
  start : Metric ids B T
  stop : Metric ids B U
  visibleEq : Held ids T U
  slower : ∀ i∈ids, ∀ j<B, Later (T i j) (U i j)
  active : Stable ids (List.range B) T U
  shared : Compatible ids B T U

def Interval (ids : Word) (B : Nat) (T U V : Winners.Table) :=
  ∀ i∈ids, ∀ j<B, Later (T i j) (V i j) ∧ Later (V i j) (U i j)

theorem middle {a b c : Option Nat} (s : Later a b) (t : Later b c) (e : a=c) :
    a=b := by
  subst c
  cases a <;> cases b <;> simp [Later] at * <;> omega

theorem sameVis (h : Rise ids B T U) (v : Interval ids B T U V) : Held ids T V := by
  intro i p j q
  obtain ⟨a,b⟩ := v _ p _ (h.start.inside _ q)
  exact middle a b (h.visibleEq i p j q)

theorem intervalSame (h : Rise ids B T U) (v : Interval ids B T U V) :
    Edits.Same ids (List.range B) T V := by
  have s : Slows ids (List.range B) T V :=
    fun _ m => (v _ m.1 _ (List.mem_range.mp m.2)).1
  apply (slowLaw s).mpr
  constructor
  · intro i j a b
    simp [Reach,Duel.Data.row,Duel.Data.restrict,sameVis h v i a j b]
  intro c m
  obtain ⟨a,b⟩ := (value m).1
  have q := v _ a _ (List.mem_range.mp b)
  exact middle q.1 q.2 (h.active c m)

def GoodTri (ids : Word) (B : Nat) (T V : Winners.Table) :=
  ∀ i∈ids, ∀ j∈ids, i≠j → ∀ k<B, ∀ d n, T i j=some d → V j k=some n →
    ∃ b, V i k=some b ∧ b≤d+n

theorem fit (h : Rise ids B T U) (v : Interval ids B T U V) (z : GoodTri ids B T V) :
    Fits ids B T V := by
  have s := sameVis h v
  refine ⟨⟨h.start.inside,fun i p => (s i p i p).symm.trans (h.start.self i p),?_,?_⟩,
    intervalSame h v⟩
  · intro i p j q e
    obtain ⟨d,g,t⟩ := (v i p j q).1 0 e
    exact h.start.zero _ p _ q (by rwa [show d=0 by omega] at g)
  intro i p j q k r d n a b
  by_cases e : i=j
  · subst j;exact ⟨n,b,by omega⟩
  exact z i p j q e k r d n ((s i p j q).trans a) b

#print axioms intervalSame
end Geometry
end Rewire
end Envelope

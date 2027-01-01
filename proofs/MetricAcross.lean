import MetricPool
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
open Atomic
variable {ts : Word}
open Guarded
variable {q : Guarded.Query}

theorem across (c : Correct q) (h : Metric ids B A) (z : j<B)
    (b : Capping.Small ids (List.range B) r A) (w : Road ids B m T U)
    (a : Edits.Same ids (List.range B) A T)
    (v : Seen q ids B (r+1) m j A (select A (Capping.cap (r+1) T) [j])) :
    Seen q ids B (r+1) m j A (select A (Capping.cap (r+1) U) [j]) := by
  induction w with
  | join l _ f g => exact g (Edits.trans a (ends l).2.2) (f a v)
  | @move T U _ g s l =>
    obtain ⟨X,f,e⟩ := v
    obtain ⟨Y,u,p⟩ := covers c h (clipped g r) z (Capping.bounded _ _ _ _)
      (Capping.uniform (Edits.trans a s) b)
    have lim : hamming ids (List.range B) (select A (Capping.cap (r+1) T) [j])
        (select A (Capping.cap (r+1) U) [j]) ≤
        hamming ids (List.range B) (Capping.cap (r+1) T) (Capping.cap (r+1) U) :=
      (distinct _).length_le_of_subset (fun _ d => (restrictDiff d).1)
    have t := Nat.le_trans (SearchWidth.shift e p)
      (Nat.le_trans lim (Nat.le_trans (Capping.narrow ..) l))
    exact ⟨Y,(Flood.complete (Nat.le_refl _)).2 Y u X f (decide_eq_true t),p⟩

theorem transferCap (s : Capping.Small ids (List.range B) r U) (j : Nat) :
    Agree ids (List.range B) (select T U [j]) (select T (Capping.cap (r+1) U) [j]) := by
  intro d a
  by_cases e : d.2=j
  · simp only [Edits.get,select,List.mem_singleton,e,ite_true]
    have t := Capping.fixed (Capping.increase s) d a
    simpa [Edits.get,e] using t
  simp [Edits.get,select,e]

theorem complete (c : Correct q) (z : j<B)
    (b : Capping.Small ids (List.range B) r T) (d : Capping.Small ids (List.range B) r U)
    (w : Road ids B m T U) : Seen q ids B (r+1) m j T (select T U [j]) := by
  have a : Seen q ids B (r+1) m j T (select T (Capping.cap (r+1) T) [j]) := by
    refine ⟨T,(Flood.complete (Nat.le_refl _)).1 (List.mem_singleton_self _),?_⟩
    intro x p
    exact ((transferCap (T:=T) b j) _ p).symm.trans (by simp [Edits.get,select])
  obtain ⟨X,f,e⟩ := across c (ends w).1 z b w (Edits.refl _ _ _) a
  exact ⟨X,f,fun _ u => ((transferCap d j) _ u).trans (e _ u)⟩

#print axioms complete
end Width
end Geometry
end Rewire
end Envelope

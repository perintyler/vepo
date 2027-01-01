import BoxFlood
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

namespace Geometry
open Duel.Data
variable {ids : Word} {T U : Winners.Table}
namespace Fixed
variable {k : Nat}
variable {z : Nat}

namespace Jump
variable {bD : Bool} {V : Winners.Table}
variable {A C : Winners.Table}

theorem across (a : Real ids B T E) (s : Edits.Same ids (List.range B) T U)
    (w : Link ids B bD U V) : Seen ids B bD T U ↔ Seen ids B bD T V := by
  induction w with
  | stay u v =>
    have e := agree u.1 v.1
    exact ⟨fun ⟨X,m,h⟩ => ⟨X,m,fun i p => (e i p).symm.trans (h i p)⟩,
      fun ⟨X,m,h⟩ => ⟨X,m,fun i p => (e i p).trans (h i p)⟩⟩
  | move t =>
    exact ⟨fun h => step a s h (adjacentLaw.mpr (.inl t)),
      fun h => step a (Edits.trans s t.1) h (adjacentLaw.mpr (.inr t))⟩
  | back t ih => exact (ih (Edits.trans s (Edits.symm (invariant t)))).symm
  | join t _ h g => exact (h s).trans (g (Edits.trans s (invariant t)))

def solve (ids : Word) (B : Nat) (bD : Bool) (T U : Winners.Table) :=
  feasible ids B bD T &&
    (SearchWidth.equal ids (List.range B) U T ||
      (visited ids B bD T).any (SearchWidth.equal ids (List.range B) U))

theorem solveLaw : solve ids B bD T U=true ↔ Link ids B bD T U := by
  simp only [solve,Bool.and_eq_true,feasibleLaw,Bool.or_eq_true,
    List.any_eq_true,SearchWidth.equalLaw]
  constructor
  · rintro ⟨⟨E,a⟩,e|h⟩
    · exact .stay a ⟨reflect a.1 (fun _ m => (e _ m).symm),a.2⟩
    exact sound a h
  intro w
  obtain ⟨E,a⟩ := (endpoints w).1
  refine ⟨⟨E,a⟩,.inr ((across a.1 (Edits.refl _ _ _) w).mp ?_)⟩
  exact ⟨T,(Flood.complete (Nat.le_refl _)).1 (List.mem_singleton_self _),fun _ _ => rfl⟩

variable {f g : Nat → Word}
def test (ids : Word) (B : Nat) (bD : Bool) (f g : Nat → Word) :=
  solve ids B bD (Planner.table B f) (Planner.table B g)

theorem verified (a : Box (visible ids) (Planner.arcs f) B)
    (b : Box (visible ids) (Planner.arcs g) B)
    (u : Mode bD (Planner.arcs f)) (v : Mode bD (Planner.arcs g)) :
    test ids B bD f g=true ↔
    Toggles (visible ids) B (Mode bD) (Planner.arcs f) (Planner.arcs g) :=
  solveLaw.trans (equivalent ⟨⟨a,Planner.realizes a⟩,u⟩ ⟨⟨b,Planner.realizes b⟩,v⟩)

#print axioms solveLaw
#print axioms verified
end Jump
end Fixed
end Geometry
end Rewire
end Envelope

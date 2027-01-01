import QuotientLink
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

theorem project (w : Toggles (visible ids) B (Mode bD) E F)
    (a : State ids B bD T E) (b : State ids B bD U F) : Link ids B bD T U := by
  induction w generalizing T U with
  | stay => exact .stay a b
  | move _ _ _ _ n o t p => exact projectMove a b ((observer a.1 b.1).mpr p) o t n
  | back _ h => exact .back (h b a)
  | join t _ h g =>
    have aux {A C} (z : Toggles (visible ids) B (Mode bD) A C) :
        (Box (visible ids) A B ∧ Mode bD A) ∧ (Box (visible ids) C B ∧ Mode bD C) := by
      induction z with
      | stay l r => exact ⟨⟨l,r⟩,l,r⟩
      | move l r u v => exact ⟨⟨l,u⟩,r,v⟩
      | back _ j => exact j.symm
      | join _ _ j k => exact ⟨j.1,k.2⟩
    obtain ⟨l,m⟩ := (aux t).2
    obtain ⟨_,s⟩ := hasTable l
    exact .join (h a ⟨s,m⟩) (g ⟨s,m⟩ b)

theorem equivalent (a : State ids B bD T E) (b : State ids B bD U F) :
    Link ids B bD T U ↔ Toggles (visible ids) B (Mode bD) E F :=
  ⟨fun w => lift w a b,fun w => project w a b⟩

theorem byRows (a : State ids B bD T E) (b : State ids B bD U F) :
    Link ids B bD T U ↔ Track (visible ids) B (Mode bD) E F := by
  have h : Closed (Mode bD) :=
    fun A C i o u v D g e => closedDAG A C i o (u e) (v e) D g
  exact (equivalent a b).trans (serialize h).symm

#print axioms equivalent
#print axioms byRows
end Jump
end Fixed
end Geometry
end Rewire
end Envelope

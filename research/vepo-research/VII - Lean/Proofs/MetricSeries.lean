import MetricHeld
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
variable {P : Winners.Table → Prop}

inductive Series (ids : Word) (B : Nat) (P : Winners.Table → Prop) :
    Winners.Table → Winners.Table → Prop
  | rest {T U : Winners.Table} : P T → P U → Agree ids (List.range B) T U → Series ids B P T U
  | edit {T U : Winners.Table} {c : Cell} : P T → P U → Step ids (List.range B) T U c → Series ids B P T U
  | join {T U V : Winners.Table} : Series ids B P T U → Series ids B P U V → Series ids B P T V

theorem backwards (s : Series ids B P T U) : Series ids B P U T := by
  induction s with
  | rest a b e => exact .rest b a (fun _ m => (e _ m).symm)
  | edit a b e => exact .edit b a (flip e)
  | join _ _ a b => exact .join b a

theorem forgetSeries (s : Series ids B P T U) : EquivData ids B T U := by
  apply Edits.characterization.mp
  induction s with
  | rest _ _ e => exact ⟨_,.done e⟩
  | edit _ _ e => exact ⟨_,.next e (.done (fun _ _ => rfl))⟩
  | join _ _ a b =>
    obtain ⟨_,v⟩ := a
    obtain ⟨_,w⟩ := b
    exact ⟨_,joins v w⟩

theorem validEnds (s : Series ids B P T U) : P T ∧ P U := by
  induction s with
  | rest a b | edit a b => exact ⟨a,b⟩
  | join _ _ a b => exact ⟨a.1,b.2⟩

theorem obstacle (s : Series ids B (Metric ids B) T U) : Compatible ids B T U := by
  induction s with
  | @rest R S _ _ e =>
    intro i p _ j b
    rw [show R i j=S i j from e (i,j) ⟨p,List.mem_range.mpr b⟩]
  | @edit R S c a b e =>
    have v := held a b ⟨e.1,Edits.frozen e⟩
    rintro i p ⟨j,q,z,r,t⟩ k l
    have u := reachTogether a p q l r t
    have g := reachTogether b p q l (by rwa [← v _ p _ q]) (by rwa [← v _ q _ p])
    by_cases w : (i,k)=c
    · have y : R j k=S j k := e.2.2.2 (j,k) ⟨q,List.mem_range.mpr l⟩ (by grind)
      rw [u,g,y]
    rw [show R i k=S i k from e.2.2.2 _ ⟨p,List.mem_range.mpr l⟩ w]
  | join r _ a b =>
    have v := held (validEnds r).1 (validEnds r).2 (forgetSeries r)
    exact fun i p u j w => (a i p u j w).trans (b _ p ((tiedLaw v p).mp u) _ w)

#print axioms obstacle
end Geometry
end Rewire
end Envelope

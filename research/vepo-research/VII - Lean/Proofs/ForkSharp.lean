import ForkEnd
namespace Envelope
namespace ForkHorizon
open RankedFork AuditWalk ForkClass
variable {ids w hs : Word} {es : Edges} {I : Nat → Prop} {H : Row} {a b x y z c d i B h k m n : Nat}

variable {loop : Bool} {T j : Nat}

theorem many (g : Setup ids x y i T) : Many (visible ids) :=
  ⟨x,y,g.left,g.right,g.diff⟩

theorem threshold (g : Setup ids x y i T) (r : i<B) (t : 2≤k) :
    Through (visible ids) (expose ids (exampleGraph ids x y i T n loop))
      (row (visible ids) B i) k ↔ k<jump i y (n+1+loop.toNat) := by
  rw [criterion unit (many g) g.inv r t,and_iff_right (direct g),jumpLaw t]
  constructor
  · exact fun a => a x y g.left g.right g.diff _ ⟨g.left,distance g⟩
  rintro l a b u v d m ⟨_,p⟩
  obtain ⟨rfl,_⟩ := onlyEnd g u v d p
  unfold Before at *
  omega

theorem sharp (g : Setup ids x y i T) (r : i<B) :
    first ids (exampleGraph ids x y i T n loop) B i =
      some (jump i y (n+1+loop.toNat)) := by
  have v : World (visible ids) B i := ⟨Nat.le_of_lt r,g.inv⟩
  have t : 2≤jump i y (n+1+loop.toNat) := Nat.le_max_left ..
  have bad := (not_congr (threshold (loop:=loop) (n:=n) g r t)).mpr (Nat.lt_irrefl _)
  cases e : first ids (exampleGraph ids x y i T n loop) B i with
  | none =>
    rw [first,List.min?_eq_none_iff] at e
    exact (bad ((boundary (many g) v t).mpr (by simp [e]))).elim
  | some k =>
    have d := lower (List.min?_eq_some_iff.mp e).1
    have h := (not_congr (agreementBelow (many g) v e t)).mp bad
    have a := (not_congr (threshold (n:=n) (loop:=loop) g r d)).mp
      ((not_congr (agreementBelow (many g) v e d)).mpr (Nat.lt_irrefl _))
    exact congrArg some (by omega)

theorem high (g : Setup ids x y i T) (r : i<B) (b : i<y) :
    first ids (exampleGraph ids x y i T n loop) B i = some (n+2+loop.toNat) := by
  rw [sharp g r]
  unfold jump
  rw [ite_eq_left (Nat.le_of_lt b)]
  exact congrArg some (by omega)

theorem low (g : Setup ids x y i T) (r : i<B) (b : y<i) :
    first ids (exampleGraph ids x y i T n loop) B i = some (max 2 (n+1+loop.toNat)) := by
  simp [sharp g r,jump,Nat.not_le_of_lt b]

#print axioms threshold
#print axioms sharp
#print axioms high
#print axioms low
end ForkHorizon
end Envelope

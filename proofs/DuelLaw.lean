import DuelRows
namespace Envelope
namespace Duel
open Winners Copies
variable {H G : Row} {I : Nat → Prop} {w ids left right : Word} {T U : Table}
  {B i j x y c n : Nat}

def NoWin (I : Nat → Prop) (H G : Row) :=
  ∀ i, ¬ Residual.Live (joint H G) I [] (2*i+1)

theorem directional : NoWin I H G ↔ ∀ w, Over I w → 2 ≤ w.length → Improves H G w := by
  constructor
  · intro no w o l i n s
    obtain ⟨c,m,b⟩ := attain (oddSum (G:=G) |>.mpr s)
    rcases sides c with ⟨j,rfl⟩|⟨j,rfl⟩
    · exact False.elim (no j ⟨w,o,l,m,b⟩)
    have e := b.2 _ _ (oddSum.mpr s)
    exact ⟨j,m,evenSum.mp b.1,by unfold Before at *;omega⟩
  rintro h i ⟨w,o,l,n,b⟩
  obtain ⟨p,g⟩ := strict.mp b
  obtain ⟨j,m,s,e⟩ := h w o l i n p.1
  exact g j m s e

theorem fromExact (e : Pure I H G) : NoWin I H G := by
  apply directional.mpr
  intro w o l i n s
  obtain ⟨c,m,b⟩ := attain s
  exact ⟨c,m,((e w o l c m).mp b).1,b.2 _ _ s⟩

theorem pureLaw : Pure I H G ↔ NoWin I H G ∧ NoWin I G H := by
  refine ⟨fun e => ⟨fromExact e,fromExact (fun w o l i n => (e w o l i n).symm)⟩,?_⟩
  rintro ⟨s,t⟩ w o l i n
  have a := directional.mp s w o l
  have b := directional.mp t w o l
  exact ⟨transfer a b,transfer b a⟩

#print axioms directional
#print axioms pureLaw
end Duel
end Envelope

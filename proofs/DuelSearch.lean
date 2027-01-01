import DuelTable
namespace Envelope
namespace Duel
open Winners Copies
variable {H G : Row} {I : Nat → Prop} {w ids left right : Word} {T U : Table}
  {B i j x y c n : Nat}

def first (T U : Table) (ids left right : Word) : Option (Nat × Word) :=
  left.findSome? fun i =>
    (findWord (mix T U) ids (tags left right) [] (2*i+1)).map (fun w => (i,w))

def sameCost (T U : Table) (ids left right : Word) :=
  (first T U ids left right).isNone && (first U T ids right left).isNone

theorem found (h : Valid H I T) (g : Valid G I U)
    (a : Listed I H ids left) (b : Listed I G ids right)
    (e : first T U ids left right = some (i,w)) :
    Over I w ∧ Picks (joint H G) w (2*i+1) := by
  obtain ⟨_,j,_,_,t,_⟩ := List.findSome?_eq_some_iff.mp e
  obtain ⟨v,r,y⟩ := Option.map_eq_some_iff.mp t
  cases y
  obtain ⟨p,_,q⟩ := correct (usable h g) (paired a b) r
  exact ⟨p,q⟩

theorem clearLaw (h : Valid H I T) (g : Valid G I U)
    (a : Listed I H ids left) (b : Listed I G ids right) :
    first T U ids left right = none ↔ NoWin I H G := by
  constructor
  · rintro e i ⟨w,o,p⟩
    have s : Common H w i := fun x m => odd.mp (((pick p.1).mp p).1 x m)
    have n := List.findSome?_eq_none_iff.mp e i (a.covers w o p.1 i s)
    obtain ⟨z,r⟩ := existsWord (usable h g) (paired a b) (u:=[]) (by simp [Over])
      (i:=2*i+1) ⟨w,o,p⟩
    simp [r] at n
  intro no
  cases e : first T U ids left right with
  | none => rfl
  | some t =>
    obtain ⟨i,w⟩ := t
    obtain ⟨o,p⟩ := found h g a b e
    exact False.elim (no i ⟨w,o,p⟩)

theorem pureTest (h : Valid H I T) (g : Valid G I U)
    (a : Listed I H ids left) (b : Listed I G ids right) :
    sameCost T U ids left right = true ↔ Pure I H G := by
  simp only [sameCost,Bool.and_eq_true,Option.isNone_iff_eq_none,
    clearLaw h g a b,clearLaw g h b a,pureLaw]

theorem trialsTest (h : Valid H I T) (g : Valid G I U)
    (a : Listed I H ids left) (b : Listed I G ids right)
    (r : Bound I H B) (s : Bound I G B) :
    sameCost T U ids left right = true ↔ Trials I H G :=
  (pureTest h g a b).trans (equivalence r s).symm

#print axioms found
#print axioms pureTest
#print axioms trialsTest
end Duel
end Envelope

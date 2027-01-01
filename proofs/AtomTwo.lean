import AtomFamily
namespace Envelope
namespace HistoryAtom
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q : Word → Prop} {F f D : Nat → Nat} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover

abbrev left : Word := [0,0,1]
abbrev right : Word := [0,0,0,1]
abbrev both : Word := [0,0,1,2]
def pair (w : Word) := w=left ∨ w=right

theorem mixedLeft : Mixed left :=
  ⟨0,by decide,1,by decide,by decide⟩

theorem mixedRight : Mixed right :=
  ⟨0,by decide,1,by decide,by decide⟩

theorem mixedBoth : Mixed both :=
  ⟨0,by decide,1,by decide,by decide⟩

theorem separate : ¬Matches left right ∧ ¬Matches right left := by
  constructor
  · rintro ⟨r,t,m,f,b⟩
    have e := b 1
    have a := HistoryShape.two m
    have l := (List.Sublist.length_le (l₁:=r) (l₂:=left) (by
      rcases t with rfl|⟨g,rfl⟩
      · exact List.Sublist.refl _
      exact List.filter_sublist.trans (MaxKey.dedupSub _)))
    rw [List.length_map,show right.count 1=1 by decide,show right.length=4 by decide] at e
    rw [show left.length=3 by decide] at l
    omega
  rintro ⟨r,t,m,f,b⟩
  have e := b 1
  rw [List.length_map,show left.count 1=1 by decide,show left.length=3 by decide] at e
  have a := HistoryShape.two m
  rcases t with rfl|⟨g,rfl⟩
  · rw [show right.length=4 by decide] at e
    omega
  have l := List.length_filter_le g right.eraseDups
  rw [show right.eraseDups.length=2 by decide] at l
  omega

theorem together : Matches both left ∧ Matches both right := by
  let f := fun x : Nat => if x=2 then 1 else 0
  refine ⟨⟨[0,1,2],.inr ⟨fun _ => true,by decide⟩,
    ⟨0,by decide,1,by decide,by decide⟩,f,?_⟩,⟨both,.inl rfl,mixedBoth,f,?_⟩⟩
  · exact permRatio (show ([0,1,2].map f).Perm left from List.Perm.refl _)
  exact permRatio (show (both.map f).Perm right from List.Perm.refl _)

#print axioms separate
#print axioms together
end HistoryAtom
end Envelope

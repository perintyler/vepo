import ShapeTransfer
namespace Envelope
namespace HistoryShape
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {F f D : Nat → Nat} {P : Nat → Bool} {B d k m i j n a b c x y z t : Nat}

theorem swap (r : Seen I H G w) : Seen I G H w := by
  intro E l t s f d o
  obtain ⟨a,b,c⟩ := r E l s t f d o
  exact ⟨a.symm,fun _ => (b _).symm,fun _ => (c _).symm⟩

theorem recover (h : Bound I H B) (g : Bound I G B) (r : Seen I H G w)
    (j : Face w v) (m : Mixed v) (o : Over I (v.map F)) (q : Best H (v.map F) c n) :
    Best G (v.map F) c n := by
  obtain ⟨u,p,t⟩ := lower h g r j m o q
  obtain ⟨z,a,b⟩ := lower g h (swap r) j m o p
  have := (unique q a).2
  exact (show u=n by omega) ▸ p

theorem law (h : Bound I H B) (g : Bound I G B) (m : Mixed w) :
    Seen I H G w ↔ Key I H G w := by
  refine ⟨fun r => ⟨reach h g m r,?_⟩,sound m⟩
  intro v j e F o c n
  exact ⟨recover h g r j e o,recover g h (swap r) j e o⟩

open Classical in
theorem policy (h : Bound I H B) (g : Bound I G B) (allow : Word → Prop) :
    (∀ w, allow w → Seen I H G w) ↔
      ∀ w, allow w → if Mixed w then Key I H G w else Alone I H G w := by
  apply forall_congr'
  intro w
  apply forall_congr'
  intro _
  split
  · exact law h g (by assumption)
  exact alone h g (by assumption)

#print axioms recover
#print axioms law
#print axioms policy
end HistoryShape
end Envelope

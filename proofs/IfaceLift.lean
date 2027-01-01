import IfaceFlat
namespace Envelope
namespace HistoryInterface
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth

theorem reached (a : Fits k I) (h : Bound I H B) (g : Bound I G B)
    (r : UnitRows I H) (s : UnitRows I G) (saw : Agree Q I H G)
    (c : CoversAt k Q P) (p : P w) (m : Mixed w) : Leaves.ReachEq I H G := by
  intro i j x y
  by_cases e : i=j
  · subst j
    exact ⟨fun _ => ⟨0,s.refl _ x⟩,fun _ => ⟨0,r.refl _ x⟩⟩
  obtain ⟨u,b,v,z,d⟩ := m
  let f : Nat → Nat := fun t => if t=u then i else j
  have o : Over I (w.map f) := by
    intro t q
    obtain ⟨l,_,rfl⟩ := List.mem_map.mp q
    unfold f
    split <;> assumption
  have t : Mixed (w.map f) :=
    ⟨i,List.mem_map.mpr ⟨u,b,by simp [f]⟩,j,List.mem_map.mpr ⟨v,z,by simp [f,Ne.symm d]⟩,e⟩
  have l : Targets k P (w.map f) :=
    ⟨t,overCap a o,w,⟨⟨u,b,v,z,d⟩,w,p,.inl rfl⟩,f,rfl⟩
  exact (recover h g r s saw c l).1 i j x y

theorem lift (c : CoversAt k Q P) : Within k Q P := by
  intro I H G B a h g r s saw w p
  by_cases m : Mixed w
  · apply HistoryShape.sound m
    refine ⟨reached a h g r s saw c p m,?_⟩
    intro v b z f o
    by_cases t : Mixed (v.map f)
    · have d : Targets k P (v.map f) := ⟨t,overCap a o,v,⟨z,w,p,b⟩,f,rfl⟩
      have q := (recover h g r s saw c d).2 id (by simpa)
      simpa using q
    exact constant r s o (by simpa using positive z) t
  exact (alone h g m).mpr (units r s)

#print axioms reached
#print axioms lift
end HistoryInterface
end Envelope

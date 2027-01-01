import BudgetSum
namespace Envelope
namespace HistoryCaps
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {B d k m i j n a b c x y z t : Nat}

variable {D : Nat → Nat} {b' : Bool}

theorem railThreshold (h : Bound I H B) (o : Over I w) (mx : x∈w) (my : y∈w)
    (z : x≠y) (r : 2≤w.length) (l : c<B) :
    Picks (Path (rails I B k x D) H) (w.map (tip B k)) c ↔
      ∃ n, Best H w c n ∧ n≤total k D w := by
  constructor
  · rintro ⟨_,n,u,v⟩
    obtain ⟨t,s,e⟩ := (oldSum h o l).mp u
    have f := v B _ ((rootSum h o).mpr rfl)
    refine ⟨t,⟨s,fun a j q => ?_⟩,by unfold Before at f;omega⟩
    obtain ⟨_,p⟩ := Copies.common q _ mx
    have b := (h.row _ _ _ p).2
    have := v a _ ((oldSum h o b).mpr ⟨j,q,rfl⟩)
    unfold Before at *
    omega
  rintro ⟨n,b,t⟩
  refine ⟨by simpa,_,(oldSum h o l).mpr ⟨n,b.1,rfl⟩,fun i j p => ?_⟩
  rcases Nat.eq_or_lt_of_le (two h o mx my z p) with e|f
  · subst i
    have := (rootSum h o).mp p
    unfold Before;omega
  obtain ⟨u,q,e⟩ := (oldSum h o f).mp p
  have := b.2 i u q
  unfold Before at *
  omega

theorem mixed (h : Bound I H B) (g : Bound I G B) (s : SameAt I H G d m)
    (o : Over I w) (mx : x∈w) (my : y∈w) (z : x≠y) (r : 2≤w.length)
    (f : Fits d m w) (p : Best H w c n) : ∃ t, Best G w c t ∧ t≤n := by
  let D := fun i => Copies.dist H i c
  obtain ⟨_,u⟩ := Copies.common p.1 _ mx
  have l := (h.row _ _ _ u).2
  have q : Picks (Path (rails I B n x D) H) (w.map (tip B n)) c :=
    (railThreshold h o mx my z r l).mpr ⟨n,p,Nat.le_of_eq (matchTotal p).symm⟩
  have t := (s (rails I B n x D) (legalRails h) (apartRails h) (apartRails g) _ ?_
    (image (tip B n) f)).2.1 c
  · have a := (railThreshold g o mx my z r l).mp (t.mp q)
    rwa [show total n D w=n from matchTotal p] at a
  intro i hi
  obtain ⟨j,v,rfl⟩ := List.mem_map.mp hi
  exact .inr (.inr ⟨j,o j v,rfl⟩)

#print axioms railThreshold
#print axioms mixed
end HistoryCaps
end Envelope

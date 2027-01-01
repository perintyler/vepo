import CoverSites
namespace Envelope
namespace HistoryCover
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q : Word → Prop} {F f D : Nat → Nat} {B d k m i j n a b c x y z t : Nat}

open HistoryShape FixedProbe

variable {on b' : Bool}

theorem forced (s : v⊆w) (t : Best (menu w true) v (center w) n) :
    Ratio v w := by
  intro i
  by_cases h : i∈w
  · have e := (centerSum s).mp t.1
    have a := t.2 _ _ ((rivalSum (b':=true) s h).mpr rfl)
    have b := t.2 _ _ ((rivalSum (b':=false) s h).mpr rfl)
    have := fees w v i
    unfold Before at *
    omega
  have p : i∉v := fun m => h (s m)
  simp [List.count_eq_zero_of_not_mem h,List.count_eq_zero_of_not_mem p]

theorem selfOnly (q : y∈w) (z : menu w on x y n) : y=x := by
  have := middle q
  rcases z.2 with a|a|⟨i,_,b,e,_⟩
  · exact a.1
  · have := a.2.1;omega
  have := later w i b;omega

theorem hit (m : Mixed w) : Best (menu w true) w (center w) (w.length*base w) := by
  obtain ⟨x,p,y,q,z⟩ := m
  refine ⟨(centerSum (List.Subset.refl w)).mpr rfl,fun i t a => ?_⟩
  obtain ⟨n,u,b⟩ := Copies.common a x p
  rcases b with ⟨rfl,_⟩|⟨_,rfl,_⟩|⟨j,h,b,rfl,_⟩
  · obtain ⟨_,e⟩ := Copies.common a y q
    exact (z (selfOnly p e)).elim
  · have := (centerSum (List.Subset.refl w)).mp a
    exact .inr ⟨this.symm,Nat.le_refl _⟩
  have := (rivalSum (List.Subset.refl w) h).mp a
  have := fees w w j
  have := later w j b
  cases b <;> unfold Before <;> omega

theorem gap (m : Mixed w) : ¬Exact (menu w true) (menu w false) w := by
  intro e
  have r := (e _ _).mp (hit m)
  obtain ⟨x,p,_⟩ := m
  obtain ⟨_,h⟩ := Copies.common r.1 x p
  exact Bool.false_ne_true ((centerRow p).mp h).1

#print axioms forced
#print axioms hit
#print axioms gap
end HistoryCover
end Envelope

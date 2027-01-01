import CoverPush
namespace Envelope
namespace HistoryCover
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q : Word → Prop} {F f D : Nat → Nat} {B d k m i j n a b c x y z t : Nat}

open HistoryShape FixedProbe

theorem flat (w : Word) (x i : Nat) :
    (w.map fun _ => x).count i=if i=x then w.length else 0 := by
  induction w with
  | nil => simp
  | cons j v ih =>
    by_cases e : i=x
    · subst i;simp [ih]
    simp [ih,e,Ne.symm e]

theorem sameFlat (p : 2≤u.length) (q : 2≤v.length) :
    Picks H (u.map fun _ => x) c ↔ Picks H (v.map fun _ => x) c := by
  have r : Ratio (u.map fun _ => x) (v.map fun _ => x) := by
    intro i
    simp only [List.length_map,flat]
    split <;> simp [Nat.mul_comm]
  have a : 0<(u.map fun _ => x).length := by simp;omega
  have b : 0<(v.map fun _ => x).length := by simp;omega
  constructor
  · rintro ⟨_,n,h⟩
    obtain ⟨j,t,_⟩ := carry (fun i => (r i).symm) b a h
    exact ⟨by simpa,j,t⟩
  rintro ⟨_,n,h⟩
  obtain ⟨j,t,_⟩ := carry r a b h
  exact ⟨by simpa,j,t⟩

theorem constants (h : Bound I H B) (g : Bound I G B)
    (r : Agree Q I H G) (a : Enabled Q) : Alone I H G v := by
  obtain ⟨w,t,l⟩ := a
  have d : Alone I H G w := by
    by_cases m : Mixed w
    · have e := (extracted h g r (v:=w) ⟨m,w,t,.inl rfl⟩).2
      intro x ix c
      exact and_congr_right fun _ => exists_congr fun n => e _ (by simp [Over,ix]) c n
    exact (alone h g m).mp (r _ t)
  intro x ix c
  by_cases m : 2≤v.length
  · rw [sameFlat m l,sameFlat (H:=G) m l]
    exact d _ ix _
  simp [Picks,m]

theorem unitPick (h : UnitRows I H) (p : I x) :
    Picks H (v.map fun _ => x) c ↔ 2≤v.length ∧ c=x := by
  have self : ∀ u : Word, Sum H (u.map fun _ => x) x 0 := by
    intro u
    induction u with
    | nil => rfl
    | cons i u ih => exact ⟨0,0,h.refl x p,ih,rfl⟩
  simp only [Picks,List.length_map]
  apply and_congr_right
  intro l
  have b : Best H (v.map fun _ => x) x 0 := by
    refine ⟨self _,fun y n t => ?_⟩
    cases v with
    | nil => simp at l
    | cons i v =>
      obtain ⟨a,j,b,_,rfl⟩ := t
      cases a with
      | zero => have eq : x=y := h.zero x y b;unfold Before;omega
      | succ a => exact .inl (by omega)
  exact ⟨fun ⟨_,y⟩ => (unique y b).1,by rintro rfl;exact ⟨_,b⟩⟩

theorem units (h : UnitRows I H) (g : UnitRows I G) : Alone I H G v := by
  intro x p c
  rw [unitPick h p,unitPick g p]

#print axioms sameFlat
#print axioms constants
#print axioms unitPick
#print axioms units
end HistoryCover
end Envelope

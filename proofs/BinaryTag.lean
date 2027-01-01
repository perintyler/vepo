import BinaryMinima
namespace Envelope
namespace BinaryQuery
open Copies Cells Pricing SignedFace
variable {m a j x y z i k n : Nat} {w s u v : Word}

open QueryDAG

theorem first (l : 0<m) (o : Over (vis m) w) (d : Mixed w)
    (all : ∀ x ∈ w, source m x=0) (z : a≠1) :
    Best (data m a) w (sink m 1) w.length := by
  constructor
  · apply (sum o).mpr
    refine ⟨fun x p => ⟨o x p,inside (o _ p),.inr (.inr ⟨⟨by decide,l⟩,.inl (all _ p)⟩)⟩,?_⟩
    have t : Scalar.rest (QueryDAG.project m w)=0 := by
      unfold Scalar.rest
      rw [List.length_eq_zero_iff,List.eq_nil_iff_forall_not_mem]
      intro y u
      obtain ⟨v,r⟩ := List.mem_filter.mp u
      obtain ⟨x,p,rfl⟩ := List.mem_map.mp v
      simp [all x p] at r
    have b : ¬right m a 1 := by unfold right Scalar.B;omega
    simp [amount,b,t]
  intro j n h
  obtain ⟨i,rfl⟩ := shared d h
  obtain ⟨f,rfl⟩ := (sum o).mp h
  obtain ⟨x,p,_⟩ := d
  have g := (f x p).2.2
  unfold Before sink amount Scalar.privateID Scalar.A Scalar.B at *
  omega

theorem outside (o : Over (vis m) w) (d : Mixed w)
    (b : ¬∀ x ∈ w, sees m x i) :
    Sum (data m 0) w j n ↔ Sum (data m i) w j n := by
  by_cases y : ∃ r, j=sink m r
  · obtain ⟨r,rfl⟩ := y
    rw [sum o,sum o]
    apply and_congr_right
    intro f
    have u : r≠i := by rintro rfl;exact b f
    obtain ⟨x,p,_⟩ := d
    have g := (f x p).2.2
    have e : r≠0 := by unfold Scalar.privateID Scalar.A Scalar.B at g;omega
    simp [amount,right,e,u]
  exact ⟨fun h => (y (shared d h)).elim,fun h => (y (shared d h)).elim⟩

open Classical in
noncomputable def tag (m : Nat) (w : Word) :=
  if h : ∃ x ∈ w, source m x ≠ 0 then source m (Classical.choose h) else 1

theorem insulated (p : Scalar.privateID m i) (z : tag m w ≠ i) :
    reply m 0 w = reply m i w := by
  funext j n
  apply propext
  suffices f : ∀ a b, (a=0 ∨ a=i) → (b=0 ∨ b=i) →
      reply m a w j n → reply m b w j n from
    ⟨f _ _ (.inl rfl) (.inr rfl),f _ _ (.inr rfl) (.inl rfl)⟩
  rintro a b h t ⟨l,u⟩
  refine ⟨l,?_⟩
  by_cases d : Mixed w
  · have o := over u
    by_cases y : ∀ x ∈ w, sees m x i
    · unfold tag at z
      split at z
      · rename_i v
        obtain ⟨r,k⟩ := Classical.choose_spec v
        have g := (y _ r).2.2
        unfold Scalar.A Scalar.B Scalar.privateID at *
        omega
      rename_i v
      have g : ∀ x ∈ w, source m x=0 := by grind
      have k : 0<m := Nat.lt_of_lt_of_le p.1 p.2
      have r := first k o d g (a:=a) (by omega)
      obtain ⟨rfl,rfl⟩ := unique u r
      exact first k o d g (by omega)
    have s (k r) : Sum (data m a) w k r ↔ Sum (data m b) w k r := by
      rcases h with rfl|rfl <;> rcases t with rfl|rfl <;> (first | rfl | exact outside o d y | exact (outside o d y).symm)
    exact ⟨(s _ _).mp u.1,fun _ _ g => u.2 _ _ ((s _ _).mpr g)⟩
  exact mono b u l d

#print axioms insulated
end BinaryQuery
end Envelope

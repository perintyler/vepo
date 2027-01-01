import DuplicateCost
namespace Envelope
namespace Copies
variable {H : Row} {w v : Word} {x b c k : Nat}

theorem concentrate (p : Picks H w b) :
    Switch H w b k ↔ ∃ x ∈ w, ¬ Picks H (w ++ List.replicate k x) b := by
  constructor
  · rintro ⟨v,s,l,no⟩
    obtain ⟨c,h,t⟩ := (defeats p s).mp no
    obtain ⟨x,m,y⟩ := most p c
    have z := aggregate s y
    have := Nat.mul_le_mul_right (gain H b c x) l
    exact ⟨x,m,(repeatPrice p m).mpr ⟨c,h,by omega⟩⟩
  rintro ⟨x,h,no⟩
  exact ⟨_,repeats h,by simp,no⟩

noncomputable def quota (H : Row) (w : Word) (b c x : Nat) :=
  (need H w b c - 1) / gain H b c x + 1

def Witness (H : Row) (w : Word) (b k : Nat) :=
  ∃ c, Common H w c ∧ ∃ x ∈ w, 0 < gain H b c x ∧ quota H w b c x = k

theorem threshold (p : Picks H w b) :
    Switch H w b k ↔ ∃ j, Witness H w b j ∧ j ≤ k := by
  rw [concentrate p]
  constructor
  · rintro ⟨x,m,no⟩
    obtain ⟨c,h,z⟩ := (repeatPrice p m).mp no
    have a := positive p h
    have g : 0 < gain H b c x := by
      by_cases e : gain H b c x=0
      · rw [e,Nat.mul_zero] at z
        omega
      omega
    exact ⟨_,⟨c,h,x,m,g,rfl⟩,(Nat.div_lt_iff_lt_mul g).mpr (by omega)⟩
  rintro ⟨_,⟨c,h,x,m,g,rfl⟩,t⟩
  have l := (Nat.div_lt_iff_lt_mul g).mp
    (show (need H w b c-1)/gain H b c x < k from t)
  exact ⟨x,m,(repeatPrice p m).mpr ⟨c,h,by omega⟩⟩

theorem first (p : Picks H w b) (h : ∃ k, Switch H w b k) :
    ∃ j, Witness H w b j ∧ ∀ k, Switch H w b k ↔ j ≤ k := by
  obtain ⟨k,y⟩ := h
  obtain ⟨i,q,_⟩ := (threshold p).mp y
  obtain ⟨j,w,l⟩ := least (p:=Witness H w b) ⟨i,q⟩
  refine ⟨j,w,fun k => ?_⟩
  rw [threshold p]
  exact ⟨fun ⟨i,a,g⟩ => Nat.le_trans (l i a) g,fun e => ⟨j,w,e⟩⟩

theorem stable (p : Picks H w b) :
    (∀ v, v ⊆ w → Picks H (w++v) b) ↔
      ∀ c, Common H w c → ∀ x ∈ w, dist H x b ≤ dist H x c := by
  constructor
  · intro all c h x m
    apply Nat.le_of_not_gt
    intro gt
    have q : Witness H w b (quota H w b c x) := ⟨c,h,x,m,by unfold gain;omega,rfl⟩
    obtain ⟨v,s,_,no⟩ := (threshold p).mpr ⟨_,q,Nat.le_refl _⟩
    exact no (all _ s)
  intro cmp v sub
  apply Classical.byContradiction
  intro no
  have sw : Switch H w b v.length := ⟨v,sub,Nat.le_refl _,no⟩
  obtain ⟨_,⟨c,h,x,m,g,_⟩,_⟩ := (threshold p).mp sw
  have := cmp c h x m
  unfold gain at g
  omega

#print axioms concentrate
#print axioms threshold
#print axioms first
#print axioms stable
end Copies
end Envelope

import SignedSupport
namespace Envelope
namespace SignedFace
open Copies MaxKey Residual Cells
variable {I : Nat → Prop} {H G : Row} {s u v w r t : Word} {i j : Nat} {n : Int}

theorem shift (a : Pure I H G) (o : Over I (u++v++r))
    (p : Picks H (u++v++r) i) :
    ∃ j, Picks H ((u++v++r)++(u++u++r)) j ∧
      (val H u v j < val G u v i ∨ (j=i ∧ val H u v j = val G u v i)) := by
  have h : u++u++r ⊆ u++v++r := by
    intro x m
    simp at m ⊢
    grind
  obtain ⟨j,y⟩ := Prices.extend p h
  obtain ⟨b,f⟩ := Prices.agree a o p
  obtain ⟨c,g⟩ := Prices.agree a (Prices.longer o h) y
  have z := ((pick p.1).mp p).2 j ((eligible h).mp ((pick y.1).mp y).1)
  have q := ((pick c.1).mp c).2 i ((eligible h).mpr ((pick b.1).mp b).1)
  refine ⟨j,y,?_⟩
  simp only [val,added,Before] at f g z q ⊢
  omega

theorem lower (a : Pure I H G) (b : s ≠ []) (o : Over I s) (x : u ⊆ s) (y : v ⊆ s)
    (z : Present I G s i) :
    ∃ j, Present I H s j ∧
      (val H u v j < val G u v i ∨ (j=i ∧ val H u v j = val G u v i)) := by
  have p : Present I H s i := fun k m => (invariant a).mpr (z k m)
  have h : u++v++s ⊆ s :=
    List.append_subset.mpr ⟨List.append_subset.mpr ⟨x,y⟩,fun _ m => m⟩
  obtain ⟨t,e,q⟩ := fits p b h
  have r : Over I ((u++v++s)++t) :=
    fun k m => (List.mem_append.mp m).elim (fun l => o k (h l)) (e k)
  rw [List.append_assoc] at q r
  obtain ⟨j,w,l⟩ := shift a r q
  have wOver : Over I ((u++v++(s++t))++(u++u++(s++t))) := by
    apply Prices.longer r
    intro k m
    simp at m ⊢
    grind
  exact ⟨j,realized wOver w (fun k m => by simp [m]),l⟩

theorem preserves (a : Pure I H G) (b : s ≠ []) (o : Over I s)
    (x : u ⊆ s) (y : v ⊆ s) (h : Face I H s u v i n) :
    Face I G s u v i n := by
  obtain ⟨p,e,r⟩ := h
  have l : ∀ j, Present I G s j → n ≤ val G u v j := by
    intro j z
    obtain ⟨k,d,f⟩ := lower a b o x y z
    have := r _ d
    omega
  obtain ⟨k,d,f⟩ := lower (Prices.symmetric a) b o x y p
  have := l _ d
  exact ⟨fun _ m => (invariant a).mp (p _ m),by rcases f with u|⟨rfl,_⟩ <;> omega,l⟩

theorem forward (a : Pure I H G) : SameFaces I H G :=
  fun _ b o _ _ x y _ _ => ⟨preserves a b o x y,preserves (Prices.symmetric a) b o x y⟩

#print axioms forward
end SignedFace
end Envelope

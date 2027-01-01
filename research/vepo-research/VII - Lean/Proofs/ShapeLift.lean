import ShapePolicy
namespace Envelope
namespace HistoryShape
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {F f D : Nat → Nat} {P : Nat → Bool} {B d k m i j n a b c x y z t : Nat}

theorem improves (s : Separate I H E) (h : Scores I H G w) :
    Improves (Path E H) (Path E G) (w.map f) := by
  intro i k a
  by_cases e : E.fresh i
  · exact ⟨i,k,freshSum s e a,.inr ⟨rfl,Nat.le_refl _⟩⟩
  obtain ⟨F,ls⟩ := HistoryCaps.coherent s e
  obtain ⟨u,b,o,lift,p,r⟩ := ls _ k a
  obtain ⟨j,n,g⟩ := attain p
  have y := g.2 i b p
  have t : Exact H G ((w.map f).map F) := by
    rw [List.map_map] at o ⊢
    exact h _ o
  exact ⟨j,_,lift G j n ((t j n).mp g).1,by unfold Before at *;omega⟩

theorem equalPicks (s : Separate I H E) (r : Separate I G E)
    (h : 2≤w.length → Scores I H G w) :
    ∀ i, Picks (Path E H) (w.map f) i ↔ Picks (Path E G) (w.map f) i := by
  intro i
  apply and_congr_right
  intro l
  have a := h (by simpa using l)
  have b : Scores I G H w := fun F o c n => (a F o c n).symm
  exact exists_congr fun _ => ⟨transfer (improves s a) (improves r b),
    transfer (improves r b) (improves s a)⟩

theorem sound (m : Mixed w) (h : Key I H G w) : Seen I H G w := by
  intro E _ s r f t o
  have eq : maxima (Path E H) (w.map f) = maxima (Path E G) (w.map f) := by
    apply List.filter_congr
    intro y hy
    have z := o y (List.mem_eraseDups.mp hy)
    have q : ∀ x, Reach (Path E H) x y ↔ Reach (Path E G) x y :=
      fun _ => ⟨Leaves.pass s (fun x y u v => (h.1 x y u v).mp) z,
        Leaves.pass r (fun x y u v => (h.1 x y u v).mpr) z⟩
    apply Bool.eq_iff_iff.mpr
    simp only [decide_eq_true_eq,q]
  refine ⟨eq,equalPicks s r (fun _ => h.2 _ (.inl rfl) m),?_⟩
  rw [eq,maxima,ordered t,List.filter_map]
  apply equalPicks s r
  exact fun l => h.2 _ (.inr ⟨_,rfl⟩) (mix (List.filter_sublist.nodup (Arms.distinct w)) l)

#print axioms improves
#print axioms sound
end HistoryShape
end Envelope

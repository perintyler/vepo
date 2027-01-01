import PinCover
namespace Pins
variable {V W : Type} {G : Graph V} {H : Graph W} {k l a b : Nat}

def edge (f : V → W) (e : V × V) := (f e.1,f e.2)
def join (G : Graph V) (H : Graph W) : Graph (Sum V W) :=
  G.map (edge .inl) ++ H.map (edge .inr)

theorem size : (join G H).length = G.length + H.length := by simp [join]

theorem add (P : Sum V W × Sum V W → Prop) : count P (join G H) =
    count (fun e => P (edge .inl e)) G + count (fun e => P (edge .inr e)) H := by
  simp [join,count,List.filter_map,Function.comp_def]

theorem errors (z : Input (Sum V W)) :
    defect (join G H) z = defect G (z ∘ Sum.inl) + defect H (z ∘ Sum.inr) :=
  add _

theorem shared (x y : Input (Sum V W)) :
    common (join G H) x y ≤ common G (x ∘ Sum.inl) (y ∘ Sum.inl) +
      common H (x ∘ Sum.inr) (y ∘ Sum.inr) := by
  unfold common credit
  rw [add]
  apply Nat.add_le_add
  · apply more
    rintro _ _ ⟨u,m⟩
    refine ⟨u,?_⟩
    rintro _ (rfl|rfl)
    · exact m _ (.inl rfl)
    · exact m _ (.inr rfl)
  · apply more
    rintro _ _ ⟨u,m⟩
    refine ⟨u,?_⟩
    rintro _ (rfl|rfl)
    · exact m _ (.inl rfl)
    · exact m _ (.inr rfl)

theorem accumulate {R : Input (Sum V W) → Prop} {P : Input V → Prop} {Q : Input W → Prop}
    (p : ∀ z, R z → P (z ∘ Sum.inl)) (q : ∀ z, R z → Q (z ∘ Sum.inr)) :
    credit G P + credit H Q ≤ credit (join G H) R := by
  unfold credit
  rw [add]
  exact Nat.add_le_add (more (fun _ _ ⟨u,h⟩ => ⟨u,fun z e => h _ (p z e)⟩))
    (more (fun _ _ ⟨u,h⟩ => ⟨u,fun z e => h _ (q z e)⟩))

theorem multiply (x : Family G k a) (y : Family H l b) (pos : 0 < b) :
    Family (join G H) (k+l) (a*b) := by
  obtain ⟨f,u,s⟩ := x
  obtain ⟨g,v,t⟩ := y
  let i (r : Fin (a*b)) : Fin a := ⟨r.val/b,(Nat.div_lt_iff_lt_mul pos).mpr r.isLt⟩
  let j (r : Fin (a*b)) : Fin b := ⟨r.val%b,Nat.mod_lt _ pos⟩
  let z r := Sum.elim (f (i r)) (g (j r))
  refine ⟨z,fun r => ?_,fun r m h => ?_⟩
  · rw [errors]
    exact Nat.add_le_add (u _) (v _)
  · have both : k+l ≤ common G (f (i r)) (f (i m)) + common H (g (j r)) (g (j m)) :=
      Nat.le_trans h (shared _ _)
    have hu := Nat.le_trans (left (G:=G) (f (i r)) (f (i m))) (u (i r))
    have hv := Nat.le_trans (left (G:=H) (g (j r)) (g (j m))) (v (j r))
    have eq : r.val/b = m.val/b := congrArg Fin.val (s (i r) (i m) (by omega))
    have rem : r.val%b = m.val%b := congrArg Fin.val (t (j r) (j m) (by omega))
    apply Fin.ext
    have rr := Nat.mod_add_div r.val b
    rw [eq,rem] at rr
    exact rr.symm.trans (Nat.mod_add_div m.val b)

#print axioms multiply
end Pins

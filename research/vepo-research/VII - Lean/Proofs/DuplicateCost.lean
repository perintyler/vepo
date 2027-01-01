import ShortestRows
namespace Envelope
namespace Copies
variable {H : Row} {w v : Word} {x b c k : Nat}

/-- One extra unit is needed if a tied rival would lose on rank. -/
noncomputable def need (H : Row) (w : Word) (b c : Nat) :=
  cost H w c + (if b ≤ c then 1 else 0) - cost H w b

noncomputable def gain (H : Row) (b c x : Nat) := dist H x b - dist H x c

def Switch (H : Row) (w : Word) (b k : Nat) :=
  ∃ v, v ⊆ w ∧ v.length ≤ k ∧ ¬ Picks H (w++v) b

theorem positive (p : Picks H w b) (h : Common H w c) : 0 < need H w b c := by
  have := ((pick p.1).mp p).2 c h
  unfold Before at this
  unfold need
  split <;> omega

theorem defeats (p : Picks H w b) (s : v ⊆ w) :
    ¬ Picks H (w++v) b ↔
      ∃ c, Common H w c ∧ cost H v c + need H w b c ≤ cost H v b := by
  have l := p.1
  have eq := pick (H:=H) (c:=b) (w:=w++v) (by simp;omega)
  have a := (eligible s).mpr ((pick l).mp p).1
  rw [eq,and_iff_right a]
  constructor
  · intro no
    apply Classical.byContradiction
    intro neg
    apply no
    intro c y
    have h := (eligible s).mp y
    have t := positive p h
    have z : ¬ cost H v c + need H w b c ≤ cost H v b := fun u => neg ⟨c,h,u⟩
    rw [added,added]
    unfold Before
    unfold need at t z
    split at t <;> split at z <;> omega
  rintro ⟨c,h,u⟩ all
  have := all c ((eligible s).mpr h)
  rw [added,added] at this
  unfold Before at this
  have y := positive p h
  unfold need at y u
  split at y <;> split at u <;> omega

theorem changed (p : Picks H w b) (s : v ⊆ w) :
    ¬ Picks H (w++v) b ↔ ∃ c, c ≠ b ∧ Picks H (w++v) c := by
  constructor
  · intro no
    have l := p.1
    obtain ⟨c,n,a⟩ := attain (realize ((eligible s).mpr ((pick l).mp p).1))
    have q : Picks H (w++v) c := ⟨by simp;omega,n,a⟩
    exact ⟨c,fun e => no (e ▸ q),q⟩
  rintro ⟨_,ne,_,_,h⟩ ⟨_,_,g⟩
  exact ne (unique h g).1

theorem most (p : Picks H w b) (c : Nat) :
    ∃ x ∈ w, ∀ y ∈ w, gain H b c y ≤ gain H b c x := by
  let xs := w.map (gain H b c)
  have l := p.1
  have a : xs ≠ [] := by simp [xs];intro h;subst w;simp at l
  obtain ⟨x,h,t⟩ := List.mem_map.mp (List.max_mem a)
  exact ⟨x,h,fun y m => by rw [t];exact List.le_max_of_mem (List.mem_map.mpr ⟨y,m,rfl⟩)⟩

theorem aggregate (s : v ⊆ w) (mx : ∀ y ∈ w, gain H b c y ≤ k) :
    cost H v b ≤ cost H v c + v.length*k := by
  induction v with
  | nil => simp [cost]
  | cons x v ih =>
    have y := mx x (s (by simp))
    unfold gain at y
    have z := ih (fun _ m => s (List.mem_cons_of_mem _ m))
    rw [List.length_cons,Nat.succ_mul]
    simp only [cost,List.map_cons,List.sum_cons] at z ⊢
    omega

theorem repeatPrice (p : Picks H w b) (h : x ∈ w) :
    ¬ Picks H (w ++ List.replicate k x) b ↔
      ∃ c, Common H w c ∧ need H w b c ≤ k * gain H b c x := by
  rw [defeats p (repeats h)]
  simp only [many,gain,Nat.mul_sub]
  constructor
  · rintro ⟨c,a,t⟩
    exact ⟨c,a,by omega⟩
  rintro ⟨c,a,t⟩
  have := positive p a
  exact ⟨c,a,by omega⟩

#print axioms defeats
#print axioms repeatPrice
end Copies
end Envelope

import SiblingQueue
namespace Siblings
variable {V E I A O X : Type}

def Ready (key : X → List Bool) (ps : List (Task X)) :=
  ∀ p∈ps, p.depth≤(key p.anchor).length
def Cover (key : X → List Bool) (pool : List X) := ∀ x, ∃ y∈pool, key x=key y
def need (key : X → List Bool) (pool : List X) (ps : List (Task X)) :=
  (pool.map (fun z => load key z ps)).sum

variable {key : X → List Bool} {p : Task X} {f : Offer X} {ps : List (Task X)}

theorem newReady (h : Rigid key) (v : Valid key p.anchor f) (n) (b : n≤f.size) :
    Ready key (children p f n) := by
  induction n with
  | zero => simp [Ready,children]
  | succ r ih =>
    have a := v.2 r b
    have u := ih (by omega)
    rw [children]
    dsimp only
    split
    · cases e : f.pick r with
      | none => exact u
      | some y =>
        rw [e] at a
        change common (key p.anchor) (key y)=r at a
        have l : r<(key p.anchor).length := v.1 ▸ b
        have g := long (x:=p.anchor) (y:=y) h (by omega)
        exact List.forall_mem_cons.mpr ⟨show r+1≤(key y).length by omega,u⟩
    · exact u

theorem prepared (h : Rigid key) (v : Valid key p.anchor f) (a : Ready key (p::ps)) :
    Ready key (expand p f ps) := by
  intro x m
  rcases List.mem_append.mp m with t|t
  · exact newReady h v _ (Nat.le_refl _) _ t
  · exact a x (by simp [t])

theorem decreases (h : Rigid key) (v : Valid key p.anchor f) (a : Ready key (p::ps))
    {pool : List X} (b : Cover key pool) :
    need key pool (expand p f ps)<need key pool (p::ps) := by
  have t (xs : List X) : (xs.map (fun z => hit key z p.anchor)).sum+
      need key xs (expand p f ps)=need key xs (p::ps) := by
    induction xs with
    | nil => rfl
    | cons x xs ih =>
      have e := release h v (a p (by simp)) x ps
      simp only [need,List.map_cons,List.sum_cons] at ih ⊢
      omega
  have u (xs : List X) (z : ∃ y∈xs, key p.anchor=key y) :
      0<(xs.map (fun y => hit key y p.anchor)).sum := by
    induction xs with
    | nil => simp at z
    | cons y ys ih =>
      rw [List.map_cons,List.sum_cons]
      obtain ⟨w,m,e⟩ := z
      rcases List.mem_cons.mp m with rfl|l
      · simp [hit,e]; omega
      · have := ih ⟨_,l,e⟩
        omega
  have := u pool (b p.anchor)
  have := t pool
  omega
#print axioms decreases
end Siblings

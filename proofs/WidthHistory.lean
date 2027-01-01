import WidthCount
namespace Envelope
namespace Width
open Winners Copies Duel
variable {xs ys ids ls rs w : Word} {T U : Table} {H G : Row} {I : Nat → Prop} {i k B : Nat}

def UpTo (I : Nat → Prop) (H G : Row) (k : Nat) :=
  ∀ w, Over I w → 2 ≤ w.length → Few w k → Improves H G w

def contest (T U : Table) (rs : Word) (i : Nat) :=
  problem (mix T U) (rs.map (fun j => 2*j)) [] (2*i+1)

theorem escapes (h : Valid H I T) (g : Valid G I U) (l : Listed I H ids ls)
    (r : Listed I G ids rs) (b : xs ⊆ choices (mix T U) ids (2*i+1))
    (t : Counts.Models xs ys (contest T U rs i)) :
    Over I (expand xs ys) ∧ 2 ≤ (expand xs ys).length ∧ ¬Improves H G (expand xs ys) := by
  have x : expand xs ys ⊆ choices (mix T U) ids (2*i+1) := sub.trans b
  obtain ⟨o,f⟩ := selected (usable h g) (paired l r) x
  obtain ⟨m,_,bids⟩ := parts.mp t
  refine ⟨o,m,fun test => ?_⟩
  obtain ⟨j,n,s,v⟩ := test _ _ (oddSum.mp (realize f))
  have commonRight := common (evenSum (H:=H) |>.mpr s)
  have p := Copies.lower (evenSum (H:=H) |>.mpr s)
  have z := r.covers _ o m j (common s)
  rcases bids (2*j) (List.mem_map.mpr ⟨j,z,rfl⟩) with q|q
  · exact (missLaw (usable h g) o |>.mp q) commonRight
  have := (beatLaw (usable h g) o f commonRight).mp q
  unfold Before at *
  omega

theorem small (h : Valid H I T) (g : Valid G I U) (l : Listed I H ids ls)
    (r : Listed I G ids rs) (win : Residual.Live (joint H G) I [] (2*i+1)) :
    ∃ us : Word, us.Sublist (choices (mix T U) ids (2*i+1)) ∧ us.length ≤ max 1 rs.length ∧
      ∃ zs, Counts.Models us zs (contest T U rs i) := by
  obtain ⟨w,e⟩ := existsWord (usable h g) (paired l r) (u:=[]) (by simp [Over]) win
  obtain ⟨ys,y,_⟩ := Option.map_eq_some_iff.mp e
  obtain ⟨us,b,a,zs,t⟩ := retain (Counts.found y).1
  rw [List.length_map] at a
  exact ⟨us,b,a,zs,t⟩

theorem side (h : Valid H I T) (g : Valid G I U) (l : Listed I H ids ls)
    (r : Listed I G ids rs) :
    NoWin I H G ↔ UpTo I H G (max 1 rs.length) := by
  refine ⟨fun t w o a _ => directional.mp t w o a,fun test i win => ?_⟩
  obtain ⟨us,b,a,zs,t⟩ := small h g l r win
  obtain ⟨o,m,v⟩ := escapes h g l r b.subset t
  exact v (test _ o m ⟨us,sub,a⟩)

theorem pure (h : Valid H I T) (g : Valid G I U) (l : Listed I H ids ls)
    (r : Listed I G ids rs) :
    Pure I H G ↔ UpTo I H G (max 1 rs.length) ∧ UpTo I G H (max 1 ls.length) := by
  rw [pureLaw,side h g l r,side g h r l]

theorem history (h : Valid H I T) (g : Valid G I U) (l : Listed I H ids ls)
    (r : Listed I G ids rs) (a : Bound I H B) (b : Bound I G B) :
    Substitutable I H G ↔ Leaves.ReachEq I H G ∧
      UpTo I H G (max 1 rs.length) ∧ UpTo I G H (max 1 ls.length) := by
  rw [Duel.history a b,pure h g l r]

#print axioms side
#print axioms history
end Width
end Envelope

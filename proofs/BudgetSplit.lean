import BudgetCut
namespace Envelope
namespace HistoryCaps
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {B d k m i j n a b c x y z t : Nat}

theorem fitTest (p : 2≤d) (f : Fits d m (x::w)) (z : ∀ y∈w, x=y) :
    Fits d m (test B k w) := by
  refine ⟨?_,by simpa [test] using f.2⟩
  have a : (test B k w).eraseDups ⊆ [B+k+1,tailID B k x] := by
    intro i t
    simp only [test,List.mem_eraseDups,List.mem_cons,List.mem_map] at t
    rcases t with rfl|⟨y,u,rfl⟩
    · simp
    simp [z y u]
  exact Nat.le_trans ((Arms.distinct _).length_le_of_subset a) p

theorem upper (h : Bound I H B) (g : Bound I G B) (s : SameAt I H G d m)
    (a : 2≤d) (o : Over I w) (r : 2≤w.length) (f : Fits d m w)
    (p : Best H w c n) : ∃ t, Best G w c t ∧ t≤n := by
  cases w with
  | nil => simp at r
  | cons x w =>
    by_cases e : ∃ y∈w, x≠y
    · obtain ⟨y,u,z⟩ := e
      exact mixed h g s o (by simp) (List.mem_cons_of_mem _ u) z r f p
    have z : ∀ y∈w, x=y := fun y u => Classical.byContradiction fun t => e ⟨y,u,t⟩
    have ix := o x (by simp)
    have v : Over I w := fun _ y => o _ (List.mem_cons_of_mem _ y)
    have ne : w≠[] := by intro t;subst w;simp at r
    obtain ⟨_,q⟩ := Copies.common p.1 x (by simp)
    have l := (h.row _ _ _ q).2
    have t := (s (probe I B n x) (lawful h ix) (apart h) (apart g) (test B n w) ?_
      (fitTest a f z)).2.1 c
    · exact (threshold g ix v ne l).mp (t.mp ((threshold h ix v ne l).mpr ⟨n,p,Nat.le_refl _⟩))
    intro i hi
    right
    simp only [test,List.mem_cons,List.mem_map] at hi
    rcases hi with rfl|⟨y,u,rfl⟩
    · exact .inl (by omega)
    exact .inr ⟨y,v y u,rfl⟩

#print axioms fitTest
#print axioms upper
end HistoryCaps
end Envelope

import RouteTable
namespace Envelope
namespace Arms
variable {E : Extension} {w : Word} {c d e n m M D : Nat}

def Enough (d m M : Nat) := m ≤ M ∧ m*d < (m-1)*(M-m)

theorem rootCost (s : Separate tips (arms d) E) (a : Over E.fresh w)
    (p : Sum (Path E (arms d)) w 2 n) : w.length*(d+1) ≤ n := by
  induction w generalizing n with
  | nil => simp
  | cons x w ih =>
    obtain ⟨i,j,r,t,rfl⟩ := p
    have := (price s r rfl).2 (a x (by simp))
    have := ih (fun _ m => a _ (List.mem_cons_of_mem _ m)) t
    rw [List.length_cons,Nat.succ_mul]
    omega

theorem necessary (l : Legal tips E) (budget : Size E M)
    (s : Separate tips (arms d) E) (t : Separate tips (arms e) E)
    (f : Free (Path E (arms d)) w) (h : 2 ≤ w.length) (nc : c ≠ 2)
    (b : Best (Path E (arms d)) w c n) (r : Best (Path E (arms e)) w 2 m) :
    Enough e w.length M := by
  have fresh := inputs nc f h b.1
  have cmp := r.2 c n (fixed nc b.1)
  have lo := rootCost t fresh r.1
  rw [Nat.mul_succ] at lo
  unfold Before at cmp
  obtain ⟨x,hx⟩ := List.exists_mem_of_ne_nil w (show w ≠ [] by intro eq;subst w;simp at h)
  obtain ⟨_,p⟩ := reachable b.1 hx
  rcases side p nc with a|a
  · obtain ⟨u,len,q⟩ := spare budget f.1 fresh
    have ub := charge l s nc f h u (fun z k o _ => q z k o) b
    have up := Nat.mul_le_mul_left (w.length-1) (show u.length ≤ M-w.length by omega)
    exact ⟨by omega,by omega⟩
  · have all : Over E.fresh (c::w) := by
      intro z hz
      rcases List.mem_cons.mp hz with rfl|y
      · exact a
      exact fresh z y
    obtain ⟨u,len,q⟩ := spare budget (List.nodup_cons.mpr ⟨offWord f h b.1,f.1⟩) all
    rw [List.length_cons] at len
    have ub := charge l s nc f h u (fun z k o ne => q z k (by simp [ne,o])) b
    have up := Nat.mul_le_mul_left (w.length-1) (show u.length+1 ≤ M-w.length by omega)
    rw [Nat.mul_succ] at up
    exact ⟨by omega,by omega⟩

theorem changeCost (l : Legal tips E) (budget : Size E M)
    (s : Separate tips (arms d) E) (t : Separate tips (arms e) E)
    (v : D ≤ d) (u : D ≤ e)
    (f : Free (Path E (arms d)) w) (p : Picks (Path E (arms d)) w c)
    (no : ¬ Picks (Path E (arms e)) w c) : Enough D w.length M := by
  obtain ⟨h,n,b⟩ := p
  obtain ⟨_,g⟩ := feasible (e:=e) b.1
  obtain ⟨i,m,r⟩ := attain g
  have neq : i ≠ c := by rintro rfl; exact no ⟨h,m,r⟩
  by_cases a : c=2
  · subst c
    have eq := (maximaEq e d E w).trans (fixedMax f)
    have fr := freeMax (Path E (arms e)) w
    rw [eq] at fr
    have q := necessary l budget t s fr h neq r b
    exact ⟨q.1,Nat.lt_of_le_of_lt (Nat.mul_le_mul_left _ v) q.2⟩
  by_cases y : i=2
  · subst i
    have q := necessary l budget s t f h a b r
    exact ⟨q.1,Nat.lt_of_le_of_lt (Nat.mul_le_mul_left _ u) q.2⟩
  have A := b.2 i m (fixed y r.1)
  have B := r.2 c n (fixed a b.1)
  unfold Before at A B
  omega

#print axioms necessary
#print axioms changeCost
end Arms
end Envelope

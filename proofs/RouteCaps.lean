import ForkInputs
namespace Envelope
namespace Arms
variable {E : Extension} {w : Word} {x c n d k : Nat}

def Short (E : Extension) (w : Word) (d c k : Nat) :=
  ∀ x ∈ w, ∀ n, Path E (arms d) x c n → n ≤ k+1

theorem perRoute (l : Legal tips E) (s : Separate tips (arms d) E)
    (nc : c ≠ 2) (f : Free (Path E (arms d)) w)
    (pool : Word) (bound : pool.length ≤ k)
    (avail : ∀ z, E.fresh z → z ∉ w → z ≠ c → z ∈ pool) :
    Short E w d c k := by
  obtain ⟨r,t⟩ := order l s
  intro x m n p
  obtain ⟨_,u,g,nd,spec⟩ := traceRoute t nc p
  have sub : u ⊆ x::pool := by
    intro z h
    obtain ⟨a,b,_,i,_,y⟩ := spec z h
    by_cases eq : x=z
    · exact List.mem_cons.mpr (.inl eq.symm)
    have out : z ∉ w := fun hz => f.2 z hz x m eq ⟨i,y⟩
    exact List.mem_cons_of_mem x (avail z a out (by intro e;subst z;omega))
  have := nd.length_le_of_subset sub
  rw [List.length_cons] at this
  omega

theorem caps (l : Legal tips E) (s : Separate tips (arms d) E)
    (nc : c ≠ 2) (f : Free (Path E (arms d)) w) (len : 2 ≤ w.length)
    (budget : Size E (w.length+k)) (b : Best (Path E (arms d)) w c n) :
    ∃ v, v ≤ k ∧ (v < k ∨ c < 2) ∧ Short E w d c v ∧
      n ≤ w.length + (w.length-1)*v := by
  have fresh := inputs nc f len b.1
  by_cases h : E.fresh c
  · have all : Over E.fresh (c::w) := by
      intro z hz
      rcases List.mem_cons.mp hz with rfl|y
      · exact h
      exact fresh z y
    obtain ⟨u,g,q⟩ := spare budget (List.nodup_cons.mpr ⟨offWord f len b.1,f.1⟩) all
    rw [List.length_cons] at g
    have a := fun z (t : E.fresh z) (o : z ∉ w) (ne : z ≠ c) => q z t (by simp [ne,o])
    exact ⟨u.length,by omega,.inl (by omega),perRoute l s nc f u (Nat.le_refl _) a,
      charge l s nc f len u a b⟩
  obtain ⟨x,hx⟩ := List.exists_mem_of_ne_nil w (by intro eq;subst w;simp at len)
  obtain ⟨_,p⟩ := reachable b.1 hx
  obtain ⟨u,g,q⟩ := spare budget f.1 fresh
  have a := fun z (t : E.fresh z) (o : z ∉ w) (_ : z ≠ c) => q z t o
  exact ⟨u.length,by omega,.inr ((side p nc).resolve_right h),
    perRoute l s nc f u (Nat.le_refl _) a,charge l s nc f len u a b⟩

#print axioms caps
end Arms
end Envelope

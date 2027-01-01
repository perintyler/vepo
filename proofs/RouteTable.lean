import TraceRoute
namespace Envelope
namespace Arms

def load (pool : Word) (u : Word) := (pool.filter fun z => decide (z ∈ u)).length
def volume (pool : Word) (rows : List Word) := (rows.map (load pool)).sum

theorem splitVolume (z : Nat) (pool : Word) (rows : List Word) :
    volume (z::pool) rows =
      (rows.filter fun u => decide (z ∈ u)).length + volume pool rows := by
  induction rows with
  | nil => simp [volume]
  | cons u us ih =>
    by_cases h : z ∈ u <;> simp [volume,load,h] at * <;> omega

theorem limitVolume (pool : Word) (rows : List Word)
    (no : ∀ z, ¬ ∀ u ∈ rows, z ∈ u) :
    volume pool rows ≤ (rows.length-1)*pool.length := by
  induction pool with
  | nil =>
    clear no
    induction rows <;> simp_all [volume,load]
  | cons z pool ih =>
    have lt : (rows.filter fun u => decide (z ∈ u)).length < rows.length := by
      apply List.length_filter_lt_length_iff_exists.mpr
      exact Classical.byContradiction (fun h => no z (fun u m =>
        Classical.byContradiction (fun t => h ⟨u,m,by simp [t]⟩)))
    rw [splitVolume,List.length_cons,Nat.mul_succ]
    omega

variable {E : Extension} {w : Word} {c d n : Nat}

theorem routeTable (l : Legal tips E) (s : Separate tips (arms d) E) (nc : c ≠ 2)
    (f : Free (Path E (arms d)) w) (pool : Word)
    (avail : ∀ z, E.fresh z → z ∉ w → z ≠ c → z ∈ pool)
    (v : Word) (sub : v ⊆ w) (p : Sum (Path E (arms d)) v c n) :
    ∃ rows : List Word, rows.length=v.length ∧ n ≤ v.length + volume pool rows ∧
      ∀ z, (∀ u ∈ rows, z ∈ u) →
        ∃ k, Sum (Path E (arms d)) v z k ∧ k+v.length ≤ n := by
  obtain ⟨r,t⟩ := order l s
  induction v generalizing n with
  | nil =>
    change n=0 at p
    subst n
    exact ⟨[],rfl,Nat.zero_le _,fun _ _ => ⟨0,rfl,Nat.le_refl _⟩⟩
  | cons x v ih =>
    obtain ⟨i,j,a,b,rfl⟩ := p
    obtain ⟨rows,len,le,all⟩ := ih (fun _ m => sub (List.mem_cons_of_mem _ m)) b
    obtain ⟨_,u,g,nd,spec⟩ := traceRoute t nc a
    have bound : u.length ≤ (x::pool.filter fun z => decide (z ∈ u)).length := by
      apply nd.length_le_of_subset
      intro z m
      obtain ⟨k,h,_,q,_,path⟩ := spec z m
      by_cases e : x=z
      · exact List.mem_cons.mpr (.inl e.symm)
      have out : z ∉ w := fun y => f.2 z y x (sub (by simp)) e ⟨q,path⟩
      exact List.mem_cons.mpr (.inr (List.mem_filter.mpr
        ⟨avail _ k out (by intro eq;subst z;omega),decide_eq_true m⟩))
    refine ⟨u::rows,by simp [len],?_,?_⟩
    · change u.length ≤ load pool u + 1 at bound
      simp [volume] at le ⊢
      omega
    intro z hit
    obtain ⟨k,h,r⟩ := all z (fun v m => hit _ (List.mem_cons_of_mem _ m))
    obtain ⟨q,lt,way⟩ := (spec z (hit u (by simp))).2.2.2
    exact ⟨q+k,⟨q,k,way,h,rfl⟩,by simp;omega⟩

theorem charge (l : Legal tips E) (s : Separate tips (arms d) E) (nc : c ≠ 2)
    (f : Free (Path E (arms d)) w) (len : 2 ≤ w.length) (pool : Word)
    (avail : ∀ z, E.fresh z → z ∉ w → z ≠ c → z ∈ pool)
    (b : Best (Path E (arms d)) w c n) :
    n ≤ w.length + (w.length-1)*pool.length := by
  obtain ⟨rows,g,h,q⟩ := routeTable l s nc f pool avail w (fun _ a => a) b.1
  have a := limitVolume pool rows (by
    intro z hit
    obtain ⟨k,t,lt⟩ := q z hit
    have := b.2 z k t
    unfold Before at this
    omega)
  rw [g] at a
  omega

#print axioms charge
end Arms
end Envelope

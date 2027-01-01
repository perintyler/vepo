import ViewBundleNeed
namespace Cache
namespace ViewBundle
open ViewSplit ViewRefine Recode ViewCore ViewBatch ViewFirst ViewShared ViewInterval ViewLoop ViewIndex ViewReset SingletonTrace Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

variable {X E O U K : Type} {L : List (Event X E) → Prop} {P : Except E X → Prop}
  {g : Label X E O} {h : Label X E U} {f : X → K} {c : Cap K}
  {s t : O} {e : Event K E} {k : K} {r : Except E X}

variable {d : Nat} {q y : List (Event X E)} {x : Event X E}
  {g₀ : View K E → O} {A : List (Event X E) → Prop}
  {u : O → List K} {v : View K E}

variable {ts us : List (List (Event X E))}

variable {m n : Nat} {w : List (Event X E)}
  {G : Nat → View K E → O}

variable {J : Type} {fine : X → J} {cap : Cap J} {proj : J → K}
  {projector : View J E → View K E}

variable {T : X → Prop} {l : List X}

theorem law (r : Coarsens fine f) :
    (PreservesAt E T f c fine cap 0 ↔ NoSplit T f c fine ∧ Bundles T f c fine cap) ∧
    (Any E T f c fine cap ↔ NoSplit T f c fine ∧ Bundles T f c fine cap) ∧
    (PreservesEach E T f c fine cap ↔ NoSplit T f c fine ∧ Bundles T f c fine cap) := by
  have s : PreservesAt E T f c fine cap 0 → NoSplit T f c fine ∧ Bundles T f c fine cap :=
    fun p => ⟨obstruction p,need p⟩
  have t : NoSplit T f c fine ∧ Bundles T f c fine cap → PreservesEach E T f c fine cap :=
    fun ⟨h,b⟩ => ViewBundle.sufficient r h b
  exact ⟨⟨s,fun h => zeroTest (relax (t h))⟩,
    ⟨fun h => s (zeroTest h),fun h => relax (t h)⟩,
    ⟨fun h => s (zeroTest (relax h)),t⟩⟩

def Short (T : X → Prop) (f : X → K) (c : Cap K) (fine : X → J) (cap : Cap J) :=
  ∀ l : List X, (∀ i∈l, T i) → (l.map fine).Nodup →
    l.length≤min c.entries (cap.entries+1) → Fits c (l.map f) → Fits cap (l.map fine)

theorem small (h : Bundles T f c fine cap) : Short T f c fine cap := by
  intro l t nd _ b
  apply shrink (h l t (packed b)) nd
  exact fun _ z => Cache.mem.mpr (List.mem_map.mp z)

theorem bound (ns : NoSplit T f c fine) (a : Short T f c fine cap) :
    Bundles T f c fine cap := by
  intro l t b
  obtain ⟨m,r,u⟩ := Residence.thin fine l
  have nd : (m.map fine).Nodup := u.symm ▸ distinct ..
  have z : (m.map f).Nodup := by
    by_cases e : m=[]
    · simp [e]
    obtain ⟨i,v⟩ := List.exists_mem_of_ne_nil _ e
    have s : Fits c [f i] :=
      shrink b (by simp) (by simpa using (show f i∈pack f l from Cache.mem.mpr ⟨i,r v,rfl⟩))
    have g := ns ⟨i,t i (r v),s⟩
    exact List.pairwise_map.mpr ((List.pairwise_map.mp nd).imp (fun p q => p (g _ _ q)))
  have k : Fits c (m.map f) := by
    apply shrink b z
    intro j y
    obtain ⟨i,v,rfl⟩ := List.mem_map.mp y
    exact Cache.mem.mpr ⟨i,r v,rfl⟩
  have short : m.length≤c.entries := by simpa using k.2.1
  have lim : m.length≤cap.entries+1 := by
    apply Classical.byContradiction
    intro no
    let n := cap.entries+1
    have first : (m.take n).length=n := List.length_take_of_le (by omega)
    have p := (List.take_sublist n m).map f
    have q := (List.take_sublist n m).map fine
    have h := a (m.take n) (fun i v => t i (r (List.mem_of_mem_take v))) (q.nodup nd)
      (by omega) (shrink k (p.nodup z) p.subset)
    have w := h.2.1
    rw [List.length_map,first] at w
    omega
  rw [← u]
  exact a m (fun i v => t i (r v)) nd (by omega) k

theorem shortLaw (r : Coarsens fine f) :
    Any E T f c fine cap ↔ NoSplit T f c fine ∧ Short T f c fine cap := by
  rw [(ViewBundle.law r).2.1]
  exact ⟨fun ⟨h,z⟩ => ⟨h,small z⟩,fun ⟨h,z⟩ => ⟨h,bound h z⟩⟩

#print axioms law
#print axioms small
#print axioms bound
#print axioms shortLaw
end ViewBundle
end Cache

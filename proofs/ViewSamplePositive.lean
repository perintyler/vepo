import ViewSampleCover
namespace Cache
namespace ViewSample
open ViewCertificate ViewMerge ViewBundle ViewSplit ViewRefine Recode ViewCore ViewBatch ViewFirst ViewShared ViewInterval ViewLoop ViewIndex ViewReset SingletonTrace Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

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

variable {i j a b : X}

variable {xs ys : List X} {ok : X → Bool}

variable [DecidableEq K] [DecidableEq J]

theorem short (cov : Reaches xs ok f) (ns : Coarsens f fine) (ref : Coarsens fine f)
    (h : excess (catalog xs ok f c fine) f c fine cap=none) :
    ViewBundle.Short (AllowedHit ok) f c fine cap := by
  intro l t nd b z
  let all := catalog xs ok f c fine
  let p := all.filter fun x => decide (fine x∈l.map fine)
  have sub : p.Sublist all := List.filter_sublist
  have below : p.map fine ⊆ l.map fine := by
    intro k r
    obtain ⟨x,m,rfl⟩ := List.mem_map.mp r
    exact of_decide_eq_true (List.mem_filter.mp m).2
  have top : l.map fine ⊆ p.map fine := by
    intro k r
    obtain ⟨x,m,rfl⟩ := List.mem_map.mp r
    have fit : Fits c [f x] :=
      shrink z (by simp) (by simpa using (show f x∈l.map f from List.mem_map_of_mem m))
    have v : fine x∈all.map fine := representedLive (a:=x) cov ns ⟨t x m,fit⟩
    obtain ⟨y,g,e⟩ := List.mem_map.mp v
    exact List.mem_map.mpr ⟨y,List.mem_filter.mpr ⟨g,decide_eq_true (e.symm ▸ r)⟩,e⟩
  have len : p.length≤l.length := by
    have u : (all.map fine).Nodup := uniqueKeys ..
    simpa using ((sub.map fine).nodup u).length_le_of_subset below
  have fit : Fits c (pack f p) := by
    apply shrink z (distinct ..)
    intro k r
    obtain ⟨x,m,rfl⟩ := Cache.mem.mp r
    obtain ⟨y,v,e⟩ := List.mem_map.mp (below (List.mem_map_of_mem m))
    exact List.mem_map.mpr ⟨y,v,ref _ _ e⟩
  exact shrink (ViewCertificate.check h sub (Nat.le_trans len b) fit) nd
    (fun _ v => Cache.mem.mpr (List.mem_map.mp (top v)))


theorem oneKey (h : Constant ok fine)
    (p : excess (catalog xs ok f c fine) f c fine cap=none) :
    Fits cap (pack fine (catalog xs ok f c fine)) := by
  have b : ∀ x∈catalog xs ok f c fine, Active (AllowedHit ok) f c x := fun _ m => active m
  have v : ((catalog xs ok f c fine).map fine).Nodup := uniqueKeys ..
  generalize catalog xs ok f c fine=l at p b v ⊢
  cases l with
  | nil => simp [pack,Fits]
  | cons x l =>
    have r := b x (by simp)
    cases l with
    | nil =>
      have z : 1≤c.entries := r.2.2.1
      exact ViewCertificate.check p (List.Sublist.refl _) (by simp;omega)
        (by simpa [pack] using r.2)
    | cons y l =>
      have e := h x y r.1 (b y (by simp)).1
      simp [e] at v

theorem passes (cov : Adequate xs ok f fine) (h : scan xs ok f c fine cap=none) :
    ViewMerge.Rule (AllowedHit ok) f c fine cap := by
  unfold scan at h
  dsimp only at h
  split at h
  · next b =>
    have no : ¬∃ a, Active (AllowedHit ok) f c a := by
      rintro ⟨a,t⟩
      obtain ⟨_,_,m⟩ := present (fine:=fine) cov.1 t
      rw [List.head?_eq_none_iff.mp b] at m
      cases m
    refine ⟨fun r => (no r).elim,.inr (limited (ViewMerge.all ⟨[],by simp [Fits],?_⟩))⟩
    rintro _ ⟨x,t,u,rfl⟩
    exact (no ⟨x,t,u⟩).elim
  next a b =>
    have m := List.mem_of_mem_head? (show a∈(catalog xs ok f c fine).head? from b)
    split at h
    · cases h
    next e =>
      obtain ⟨ns,r⟩ := cov.2 ⟨a,(active m).1⟩ e
      refine ⟨fun _ => ns,?_⟩
      split at h
      · split at h
        · next v =>
          exact .inr (limited (ViewMerge.all (ViewSample.enough cov.1 ns (fitsIff.mp v))))
        cases h
      next g =>
        split at h
        · cases h
        next u =>
          rcases r g with rev|one
          · exact .inl ⟨rev,short cov.1 ns rev u⟩
          exact .inr (limited (ViewMerge.all (ViewSample.enough cov.1 ns (oneKey one u))))

theorem sufficient (p : Adequate xs ok f fine) : Uniform E xs ok f fine :=
  fun _ _ => ⟨fun h => ViewMerge.law.2.1.mpr (passes p h),sound⟩

#print axioms short
#print axioms oneKey
#print axioms passes
#print axioms sufficient
end ViewSample
end Cache

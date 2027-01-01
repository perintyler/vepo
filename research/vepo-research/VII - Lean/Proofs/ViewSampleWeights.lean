import ViewSamplePositive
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


def isolate (k : K) : Cap K := ⟨1,0,fun a => if a=k then 0 else 1⟩

omit [DecidableEq J] in
theorem isolated {v : K} : Fits (isolate k) [v] ↔ v=k := by
  by_cases e : v=k <;> simp [Fits,isolate,e]

theorem reach (p : Uniform E xs ok f fine) : Reaches xs ok f := by
  intro a h
  apply Classical.byContradiction
  intro missing
  let c := isolate (f a)
  let d : Cap J := ⟨0,0,fun _ => 0⟩
  have empty : catalog xs ok f c fine=[] := by
    apply List.eq_nil_iff_forall_not_mem.mpr
    intro x m
    have t := active m
    exact missing ⟨x,(List.mem_filter.mp (included _ _ m)).1,t.1,isolated.mp t.2⟩
  have v := (p c d).mp (by simp [scan,empty])
  have z := ViewBundle.need (zeroTest v) [a] (by simpa [AllowedHit])
    (by simpa [pack,c] using (isolated (v:=f a) (k:=f a)).mpr rfl)
  simp [pack,Fits,d] at z

theorem spare (m : mismatch xs f fine=none)
    (b : Fits cap (pack fine (catalog xs ok f c fine))) :
    scan xs ok f c fine cap=none := by
  have n : excess (catalog xs ok f c fine) f c fine cap=none := by
    unfold excess
    apply List.find?_eq_none.mpr
    intro l h
    have s : Fits cap (pack fine l) := by
      apply shrink b (distinct ..)
      intro k r
      obtain ⟨x,v,rfl⟩ := Cache.mem.mp r
      exact Cache.mem.mpr ⟨x,(listed.mp h).1.subset v,rfl⟩
    simp [fitsIff.mpr s]
  simp only [scan,m,n,fitsIff.mpr b]
  split
  · rfl
  split <;> rfl

theorem detectSplit (p : Uniform E xs ok f fine) (t : ∃ a, ok a=true)
    (m : mismatch xs f fine=none) : Coarsens f fine := by
  obtain ⟨a,h⟩ := t
  let c := isolate (f a)
  let u := pack fine (catalog xs ok f c fine)
  let d : Cap J := ⟨u.length,(u.map fun _ => 1).sum,fun _ => 1⟩
  have b : Fits d u := ⟨distinct ..,Nat.le_refl _,Nat.le_refl _⟩
  have v := (p c d).mp (spare m b)
  exact obstruction (zeroTest v) ⟨a,h,isolated.mpr rfl⟩

#print axioms isolated
#print axioms reach
#print axioms spare
#print axioms detectSplit
end ViewSample
end Cache

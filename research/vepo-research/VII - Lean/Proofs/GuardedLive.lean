import GuardedRules
namespace Envelope
namespace Guarded
open Counts Winners Support
variable {H G : Row} {I : Nat → Prop} {w v s ids ls rs u xs ys : Word}
  {i j x n k B : Nat} {T U : Table}

variable {q : Query} {p : Rule Nat}

def mandatory (p : Rule Nat) : Clause := ⟨fun _ => false,p⟩

def rules (T : Table) (targets u : Word) (i : Nat) :=
  mandatory enough :: (u.map (fun x => mandatory (includeID x)) ++
    targets.map fun j => (⟨fun x => (T x j).isNone,beat T i j⟩ : Clause))

theorem meetsLaw : Meets (expand xs ys) p ↔ Holds xs ys p := by
  rw [Holds,dotExpand];rfl

theorem link : Admits (rules T ls u i) (expand xs ys) ↔ Models xs ys (problem T ls u i) := by
  rw [parts]
  simp [Admits,rules,mandatory,meetsLaw,includeLaw,Winners.size,List.subset_def,miss,hitLaw,or_imp,forall_and]

theorem reorder (cs : Rules) (e : w.Perm v) (a : Admits cs w) : Admits cs v := by
  intro c t
  rcases a c t with ⟨x,m,f⟩|z
  · exact .inl ⟨x,e.mem_iff.mp m,f⟩
  right
  unfold Meets
  rw [← permSum (e.map c.rule.coeff)]
  exact z

def possible (q : Query) (T : Table) (ids ls u : Word) (i : Nat) :=
  !(greatest q (rules T ls u i) (choices T ids i)).isEmpty

theorem same (h : Correct q) : possible q T ids ls u i = true ↔
    (findWord T ids ls u i).isSome = true := by
  let s := choices T ids i
  let cs := rules T ls u i
  have e : possible q T ids ls u i = true ↔ greatest q cs s ≠ [] := by
    simp [possible,cs,s]
  rw [e,nonempty h]
  simp only [findWord,Option.isSome_map]
  cases r : Counts.search (choices T ids i) (problem T ls u i) with
  | none =>
    refine ⟨?_,by simp⟩
    rintro ⟨w,a,b,_⟩
    obtain ⟨ys,y⟩ := encode a
    exact False.elim (missing.mp r ys (link.mp (reorder cs y.symm b)))
  | some ys =>
    refine ⟨by simp,fun _ => ?_⟩
    have t := (Counts.found r).1
    have l := (parts.mp t).1
    exact ⟨_,sub,link.mpr t,by intro z;rw [z] at l;contradiction⟩

theorem live (c : Correct q) (h : Valid H I T) (l : Listed I H ids ls)
    (o : Over I u) : possible q T ids ls u i = true ↔ Residual.Live H I u i :=
  (same c).trans (wordLaw h l o)

#print axioms same
#print axioms live

end Guarded
end Envelope

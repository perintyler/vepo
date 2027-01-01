import QueryWord
namespace Envelope
namespace Guarded
open Counts Winners Support
variable {H G : Row} {I : Nat → Prop} {w v s ids ls rs u xs ys : Word}
  {i j x n k B : Nat} {T U : Table}

structure Clause where
  guard : Nat → Bool
  rule : Rule Nat

abbrev Rules := List Clause
variable {cs : Rules} {ps : System Nat} {q : Query}

def active (cs : Rules) (s : Word) :=
  (cs.filter fun c => !(s.any c.guard)).map Clause.rule

def Admits (cs : Rules) (w : Word) :=
  ∀ c ∈ cs, (∃ x ∈ w, c.guard x = true) ∨ Meets w c.rule

def test (q : Query) (cs : Rules) : Test := fun s x =>
  q s (includeID x :: active cs s)

def greatest (q : Query) (cs : Rules) (ids : Word) :=
  peel (test q cs) ids.length ids

theorem testLaw (h : Correct q) :
    test q cs s x = true ↔ ∃ w : Word, w ⊆ s ∧ x ∈ w ∧ All w (active cs s) := by
  rw [test,queryWord h]
  simp only [All,List.mem_cons,or_imp,forall_and,forall_eq,hit]

theorem relax (a : Admits cs w) (m : w ⊆ s) : All w (active cs s) := by
  intro p t
  obtain ⟨c,r,rfl⟩ := List.mem_map.mp t
  obtain ⟨e,b⟩ := List.mem_filter.mp r
  rcases a c e with ⟨x,g,y⟩|z
  · have := List.any_eq_true.mpr (show ∃ x ∈ s, c.guard x = true from ⟨x,m g,y⟩)
    simp [this] at b
  exact z

theorem combine (a : All w (active cs s)) (m : s ⊆ w) : Admits cs w := by
  intro c t
  by_cases b : s.any c.guard = true
  · obtain ⟨x,z,y⟩ := List.any_eq_true.mp b
    exact .inl ⟨x,m z,y⟩
  exact .inr (a _ (List.mem_map.mpr ⟨c,List.mem_filter.mpr ⟨t,by simp [b]⟩,rfl⟩))

theorem survivesAll (h : Correct q) (a : Admits cs w) (m : w ⊆ ids) :
    w ⊆ greatest q cs ids := by
  apply survives m
  exact fun _ r _ _ t => (testLaw h).mpr ⟨w,r,t,relax a r⟩

theorem assemble (f : ∀ x ∈ s, ∃ w : Word, w ⊆ s ∧ x ∈ w ∧ All w ps)
    (m : v ⊆ s) (z : v ≠ []) :
    ∃ w : Word, w ⊆ s ∧ v ⊆ w ∧ All w ps := by
  induction v with
  | nil => contradiction
  | cons x v ih =>
    obtain ⟨w,r,t,u⟩ := f x (m (by simp))
    by_cases e : v=[]
    · exact ⟨w,r,by simp [e,t],u⟩
    obtain ⟨a,b,c,d⟩ := ih (fun _ p => m (List.mem_cons_of_mem _ p)) e
    refine ⟨w++a,List.append_subset.mpr ⟨r,b⟩,?_,add u d⟩
    exact List.cons_subset.mpr ⟨List.mem_append_left _ t,
      fun _ p => List.mem_append_right _ (c p)⟩

theorem attainAll (h : Correct q) (e : s = greatest q cs ids) (z : s≠[]) :
    ∃ w : Word, w ⊆ s ∧ s ⊆ w ∧ Admits cs w ∧ w≠[] := by
  have f : ∀ x ∈ s, test q cs s x = true := by rw [e];exact settled _ (Nat.le_refl _)
  obtain ⟨w,m,g,y⟩ := assemble (fun x t => (testLaw h).mp (f x t)) (fun _ r => r) z
  obtain ⟨x,t⟩ := List.exists_mem_of_ne_nil s z
  exact ⟨w,m,g,combine y g,List.ne_nil_of_mem (g t)⟩

theorem nonempty (h : Correct q) :
    greatest q cs ids ≠ [] ↔ ∃ w : Word, w ⊆ ids ∧ Admits cs w ∧ w ≠ [] := by
  constructor
  · intro t
    obtain ⟨v,r,_,a,z⟩ := attainAll h rfl t
    exact ⟨v,r.trans (inside ..).subset,a,z⟩
  rintro ⟨v,m,a,z⟩
  obtain ⟨x,t⟩ := List.exists_mem_of_ne_nil v z
  exact List.ne_nil_of_mem (survivesAll h a m t)

#print axioms survivesAll
#print axioms attainAll
#print axioms nonempty

end Guarded
end Envelope

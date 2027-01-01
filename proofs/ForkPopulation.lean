import ForkPlay
namespace Envelope
namespace ForkTests
open AuditWalk Leaves
variable {i j x y c n m B d k e : Nat} {w : Word} {E : Extension}

open Transcript Conformance
variable {ids : Word} {pop : List Edges} {ts : List Test}

noncomputable def misses (u v : Panel.World pop) (p t : Panel.Rule pop ids)
    (qs : List (Panel.Request pop ids)) :=
  qs.countP (fun q => report u p q != report v t q)

def diffs (u v : Panel.World pop) (ts : List Test) :=
  ts.countP (fun r => Panel.bit u.val r != Panel.bit v.val r)

theorem install (a : ts ⊆ Panel.select ids pop) (T : Nat) :
    ∃ qs : List (Panel.Request pop ids), Spaced T qs ∧ qs.length=ts.length ∧
    ∀ u v : Panel.World pop, ∀ p t : Panel.Rule pop ids, misses u v p t qs=diffs u v ts := by
  induction ts generalizing T with
  | nil => exact ⟨[],trivial,rfl,by intros;rfl⟩
  | cons r ts ih =>
    obtain ⟨q,l,g⟩ := Panel.late (a List.mem_cons_self) T
    obtain ⟨U,b⟩ := q.val.val.good.legal.1
    obtain ⟨qs,d,w,z⟩ := ih (fun _ m => a (List.mem_cons_of_mem _ m)) (U+T)
    have h : ∀ u : Panel.World pop, ∀ p : Panel.Rule pop ids, report u p q=Panel.bit u.val r := by
      intro u p
      rw [Bool.eq_iff_iff]
      simp only [report,decide_eq_true_eq,g u p]
    refine ⟨q::qs,⟨l,U+T,by omega,fun _ f => Nat.lt_of_lt_of_le (b _ f) (by omega),d⟩,
      by simp [w],?_⟩
    intro u v p t
    specialize z u v p t
    simp only [misses,diffs,List.countP_cons,h] at *
    rw [z]

theorem repeatCost {α : Type} {xs : List α} (f g : α → Bool)
    (h : xs.map f ≠ xs.map g) :
    e<(stretch (e+1) xs).countP (fun r => f r != g r) := by
  induction xs with
  | nil => exact (h rfl).elim
  | cons r xs ih =>
    by_cases a : f r=g r
    · specialize ih (fun eq => h (by rw [List.map_cons,List.map_cons,a,eq]))
      simp only [stretch,List.flatMap_cons,List.countP_append] at *
      omega
    have c : (List.replicate (e+1) r).countP (fun s => f s != g s)=e+1 := by
      simp [List.countP_eq_length_filter,a]
    simp only [stretch,List.flatMap_cons,List.countP_append,c]
    omega

open WalkLayers in
theorem fullName (v : Valid B i) :
    ((choose (book (base i) ports) ports).map Prod.fst).getD 0=i := by
  rcases v with rfl|a
  · decide +kernel
  have o : Over (visible [0,1]) ports := fun _ m => m
  have t : Best (Walk (base i)) ports i 2 := by
    have h := mixed a.1
    simp only [Best,row,Panel.restrict o] at h
    exact h
  rw [(chooseLaw audited).mpr ⟨by simp [ports],t⟩]
  rfl

#print axioms fullName

theorem population (ids : Word) (pop : List Edges) (e T : Nat) :
    let ts := Panel.select ids pop
    (∃ t : Strategy pop ids, Rising T t ∧
      ∀ u : Panel.World pop, ∀ p : Panel.Rule pop ids,
        Retry.Robust (report u p) (Panel.key ts u.val) t e (ts.length+e)) ∧
    (∃ qs : List (Panel.Request pop ids), Spaced T qs ∧ qs.length=ts.length*(e+1) ∧
      ∀ u v : Panel.World pop, ∀ p t : Panel.Rule pop ids,
        ¬Interval.Equivalent ids u.val v.val → e<misses u v p t qs) := by
  intro ts
  constructor
  · exact play (List.Subset.refl ts) (Nat.le_refl _) T []
  have a : stretch (e+1) ts ⊆ ts := by
    intro r m
    simp [stretch] at m
    grind
  obtain ⟨qs,h,l,g⟩ := install (ids:=ids) (pop:=pop) a T
  refine ⟨qs,h,l.trans (copies _ _),?_⟩
  intro u v p t d
  rw [g]
  exact repeatCost (xs:=ts) (Panel.bit u.val) (Panel.bit v.val) (fun y => d (Panel.selected.2 _ u.property _ v.property y))

#print axioms install
#print axioms population
end ForkTests
end Envelope

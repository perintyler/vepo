import PanelSelect
namespace Envelope
namespace Panel
open AuditWalk WalkLayers Conformance EmitGraph
variable {es gs us : Edges} {ids w : Word} {x y z n c B : Nat} {r : Test} {pop : List Edges}

theorem novel (t : offer ids es pop (select ids pop)=some r) (m : gs∈pop) :
    ¬Interval.Equivalent ids es gs := by
  intro e
  obtain ⟨o,q,i,k,d⟩ := offered t
  have f : key (select ids pop) es=key (select ids pop) gs :=
    List.map_congr_left fun s a => constant (validTest (selected.1 _ a)) e
  have eq := (exactKey selected m i).mp (f.symm.trans k)
  exact d (constant (validTest o) (Interval.chain e eq))

theorem count {α : Type} [DecidableEq α] (f : Edges → α) (xs : List α)
    (cover : ∀ a∈pop, f a∈xs)
    (dist : ∀ a∈pop, ∀ b∈pop, f a=f b → Interval.Equivalent ids a b) :
    (select ids pop).length ≤ xs.length-1 := by
  induction pop generalizing xs with
  | nil => simp [select]
  | cons es pop ih =>
    have g := fun a (i : a∈pop) => List.mem_cons_of_mem es i
    have c := fun a (i : a∈pop) => cover _ (g a i)
    have v := fun a (i : a∈pop) b (j : b∈pop) => dist _ (g a i) _ (g b j)
    rw [select,extend]
    cases t : offer ids es pop (select ids pop) with
    | none => exact ih xs c v
    | some r =>
      obtain ⟨_,q,i,_,_⟩ := offered t
      have y : ∀ a∈pop, f a∈xs.erase (f es) := by
        intro a j
        have ne : f a ≠ f es :=
          fun e => novel t j (dist es List.mem_cons_self a (g _ j) e.symm)
        exact (List.mem_erase_of_ne ne).mpr (c a j)
      have b := ih _ y v
      have l := List.length_pos_of_mem (y q i)
      have len := List.length_erase_of_mem (cover es List.mem_cons_self)
      simp only [Option.toList_some,List.length_append,List.length_cons,List.length_nil]
      omega

def classes (ids : Word) (pop : List Edges) :=
  (pop.map (key (select ids pop))).eraseDups

theorem bound : (select ids pop).length ≤ (classes ids pop).length-1 :=
  count (key (select ids pop)) _ (fun a m => List.mem_eraseDups.mpr
    (List.mem_map.mpr ⟨a,m,rfl⟩)) selected.2

#print axioms novel
#print axioms count
#print axioms bound
end Panel
end Envelope

import LayerSum
namespace EndTrim
namespace Layers
open scoped Classical
variable {X I : Type} {xs : List X} {A : X → Prop} {F : I → X → Prop}
variable {i : I} {is js : List I} {n d k q g : Nat} {ms : Word}

variable {W M B N m a b lo hi : Int}

variable {U V0 Y Z H J C : Int}

theorem headBound (f : I → Int) (good : I → Prop)
    (yes : ∀ i∈is, good i → f i=W)
    (no : ∀ i∈is, ¬good i → 0≤f i ∧ f i≤B) :
    0≤(is.map f).sum - hits is good*W ∧
    (is.map f).sum - hits is good*W ≤ (is.length-hits is good)*B := by
  induction is with
  | nil => simp [hits]
  | cons i is ih =>
    have a := ih (fun j h => yes j (by simp [h])) (fun j h => no j (by simp [h]))
    rw [List.map_cons,List.sum_cons,List.length_cons,Int.natCast_succ,step]
    by_cases t : good i
    · rw [ite_eq_left t,yes i (by simp) t]
      grind
    rw [ite_eq_right t]
    have := no i (by simp) t
    grind

theorem hitBounds (xs : List X) (p : X → Prop) : 0≤hits xs p ∧ hits xs p≤xs.length :=
  ⟨Int.natCast_nonneg _,Int.ofNat_le.mpr (List.length_filter_le ..)⟩

theorem layerRule (good : List I → Prop)
    (low : ∀ k, k<n → ∀ js∈picks k is, W*M ∣ weight xs A F js)
    (yes : ∀ js∈picks n is, good js → weight xs A F js=W)
    (no : ∀ js∈picks n is, ¬good js → weight xs A F js≤B)
    (next : ∀ js∈picks (n+1) is, weight xs A F js≤N)
    (noise : 0≤avoid xs A F is-U ∧ avoid xs A F is-U≤C)
    (bill : (picks n is).length*B ≤ H) (limit : (picks (n+1) is).length*N ≤ J)
    (small : H+J+C<W)
    (nonneg : 0≤B) (room : (picks n is).length<M) :
    select n W M J C U=hits (picks n is) good := by
  have b := hitBounds (picks n is) good
  have h := headBound _ good yes (fun js m v => ⟨(hitBounds _ _).1,no js m v⟩)
  have g := bonferroni (xs:=xs) (A:=A) (F:=F) (is:=is) (n:=n)
  refine scalar small b.1 (by omega) (lowDvd low) ⟨h.1,?_⟩ ⟨g.1,?_⟩ noise
  · exact Int.le_trans (Int.le_trans h.2 (Int.mul_le_mul_of_nonneg_right (by omega) nonneg)) bill
  exact Int.le_trans g.2 (Int.le_trans (sumLE _ next) limit)

#print axioms layerRule
end Layers
end EndTrim

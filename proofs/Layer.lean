import Middle
import Words
namespace PairBound
open Binary

def ones : {n : Nat} → Word n → Nat
  | 0, _ => 0
  | _+1, w => (if w 0 then 1 else 0) + ones (fun i => w i.succ)

theorem headCount {n} (w : Word n) (b : Bool) :
    ones (start b w) = (if b then 1 else 0) + ones w := by
  cases b <;> rw [ones] <;> simp [start]

def layer (n k : Nat) := (words n).filter (fun w => decide (ones w=k))

theorem layerSize (n k : Nat) : (layer n k).length = bin n k := by
  induction n generalizing k with
  | zero => cases k <;> simp [layer,ones,words,bin]
  | succ n ih =>
    unfold layer
    rw [words,List.filter_append,List.filter_map,List.filter_map,List.length_append,
      List.length_map,List.length_map]
    cases k with
    | zero =>
      simp [Function.comp_def,headCount,bin]
      rw [show (words n).filter (fun _ => false) = [] from List.filter_eq_nil_iff.mpr (by simp)]
      simpa [layer,bin] using ih 0
    | succ k =>
      simp [Function.comp_def,headCount,bin,Nat.add_comm 1]
      change (layer n (k+1)).length + (layer n k).length = _
      rw [ih,ih,Nat.add_comm]

theorem comparable {n} (x y : Word n) (le : ∀ i, x i=true → y i=true) :
    ones x < ones y ∨ x=y := by
  induction n with
  | zero => exact Or.inr (by funext i; exact Fin.elim0 i)
  | succ n ih =>
    have z := ih (fun i => x i.succ) (fun i => y i.succ) (fun i => le i.succ)
    have f := le 0
    rw [ones,ones.eq_2 n y]
    rcases z with z|z
    · left
      cases hx : x 0 <;> cases hy : y 0 <;> simp [hx,hy] at f ⊢ <;> omega
    · rw [z]
      by_cases e : x 0=y 0
      · right; funext i; cases i using Fin.cases
        · exact e
        · exact congrFun z _
      left
      cases hx : x 0 <;> cases hy : y 0 <;> simp [hx,hy] at f e ⊢

theorem code {n g} (b : g≤mid n) :
    ∃ F : Fin g → Word n, ∀ i j, i≠j → ∃ r, F i r=true ∧ F j r=false := by
  have sz : (layer n (n/2)).length=mid n := layerSize _ _
  let F (i : Fin g) := (layer n (n/2))[i.val]'(by omega)
  have w (i : Fin g) : ones (F i)=n/2 := by
    have m : F i ∈ layer n (n/2) := List.getElem_mem _
    exact of_decide_eq_true (List.mem_filter.mp m).2
  refine ⟨F,?_⟩
  intro i j ne
  apply Classical.byContradiction
  intro bad
  have h : ∀ r, F i r=true → F j r=true := by
    intro r p
    cases z : F j r
    · exact False.elim (bad ⟨r,p,z⟩)
    · rfl
  rcases comparable _ _ h with e|e
  · rw [w,w] at e; omega
  · have nd : (layer n (n/2)).Nodup := unique.filter _
    exact ne (Fin.ext (nd.getElem_inj.mp e))
#print axioms code
end PairBound

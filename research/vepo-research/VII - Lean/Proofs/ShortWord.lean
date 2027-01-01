import ShortCases
import HistoryData
namespace Envelope
namespace Brief
open Counts Winners Duel
variable {I : Nat → Prop} {H G : Row} {T U : Table} {ids targets u w xs : Word}
  {i j k B : Nat}

def Prices (T : Table) (ids : Word) (k : Nat) :=
  ∀ x ∈ ids, ∀ i, (T x i).getD 0 ≤ k

def word (T : Table) (ids targets u : Word) (i : Nat) :=
  let xs := choices T ids i
  (Short.search xs (problem T targets u i)).map (expand xs)

theorem same : word T ids targets u i = none ↔ findWord T ids targets u i = none := by
  simp only [word,findWord,Option.map_eq_none_iff,Short.same]

theorem correct (h : Valid H I T) (a : Listed I H ids targets)
    (e : word T ids targets u i = some w) : Over I w ∧ u ⊆ w ∧ Picks H w i := by
  obtain ⟨ys,t,rfl⟩ := Option.map_eq_some_iff.mp e
  obtain ⟨o,f⟩ := selected h a (sub (xs:=choices T ids i) (ys:=ys))
  exact ⟨o,(problemLaw h o f (a.covers _ o)).mp (Short.found t).1⟩

theorem problemSize (s : Prices T ids k) (l : 2 ≤ k) :
    Short.Cap (choices T ids i) k (problem T targets u i) := by
  have one (ok : Nat → Bool) : Short.Small (choices T ids i) k (hit ok) := by
    refine ⟨show 1 ≤ k by omega,fun x _ => ?_⟩
    simp only [hit]
    split <;> omega
  intro c m p n
  rcases List.mem_cons.mp m with rfl|r
  · obtain rfl := List.mem_singleton.mp n
    exact ⟨l,fun _ _ => by simp [enough];omega⟩
  rcases List.mem_append.mp r with a|a
  · obtain ⟨x,_,rfl⟩ := List.mem_map.mp a
    obtain rfl := List.mem_singleton.mp n
    exact one _
  obtain ⟨j,_,rfl⟩ := List.mem_map.mp a
  rcases List.mem_cons.mp n with rfl|n
  · exact one _
  obtain rfl := List.mem_singleton.mp n
  constructor
  · simp only [beat];split <;> omega
  intro x m
  have y := (List.mem_filter.mp m).1
  have := s x y i
  have := s x y j
  simp only [beat]
  omega

theorem count {ys : Word} (eq : ys.length=xs.length) :
    (expand xs ys).length = ys.sum := by
  induction xs generalizing ys with
  | nil => simp at eq;subst ys;rfl
  | cons x xs ih =>
    cases ys with
    | nil => simp at eq
    | cons y ys =>
      simp at eq
      simp [expand,ih eq]

theorem bound (s : Prices T ids k) (l : 2 ≤ k) (e : word T ids targets u i = some w) :
    1+w.length ≤ Short.limit k ids.length := by
  obtain ⟨ys,t,rfl⟩ := Option.map_eq_some_iff.mp e
  rw [count (Short.found t).2]
  apply Nat.le_trans (Short.size (problemSize s l) (by omega) t)
  unfold Short.limit
  have m : (choices T ids i).length ≤ ids.length := List.length_filter_le ..
  exact Nat.pow_le_pow_right (by omega) (Nat.sub_le_sub_right (Nat.pow_le_pow_right (by decide) m) _)

#print axioms same
#print axioms bound
end Brief
end Envelope

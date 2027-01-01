import CopyAdjust
namespace CutModel
namespace Transport
open Allocation

theorem adjust (vs : List Nat) (es : List Lot) (v : Volume) (n : Nat)
    (a : vs.Nodup) (h : domain vs es) (c : ∀ i, i∉vs → v i=0) (p : deficit vs es v≤n) :
    plan es (fixVolume vs es n v) ∧ distance vs v (fixVolume vs es n v)=deficit vs es v := by
  induction n generalizing v with
  | zero =>
    rw [fixVolume]
    exact doneCase _ _ _ a h c (by omega)
  | succ n ih =>
    rw [fixVolume]
    by_cases e : deficit vs es v≤0
    · simp only [ite_eq_left e]
      exact doneCase _ _ _ a h c e
    simp only [ite_eq_right e]
    cases f : (moves vs v).find? (fun u => decide (deficit vs es u<deficit vs es v)) with
    | none =>
      obtain ⟨u,m,z⟩ := progress vs es v a h (by omega)
      exact False.elim (List.find?_eq_none.mp f u m (decide_eq_true z))
    | some u =>
      simp only
      have g := List.find?_some f
      simp only [decide_eq_true_eq] at g
      obtain ⟨i,b⟩ := nearby _ _ _ a (List.mem_of_find?_eq_some f)
      obtain ⟨r,k⟩ := ih u (fun j m => (i j m).trans (c j m)) (by omega)
      specialize b (fixVolume vs es n u)
      exact ⟨r,Int.le_antisymm (by omega) (lower _ _ _ _ a h r)⟩

def correct (vs : List Nat) (es : List Lot) (v : Volume) :=
  fixVolume vs es (deficit vs es v).toNat v

theorem optimal (vs : List Nat) (es : List Lot) (v : Volume) (a : vs.Nodup)
    (h : domain vs es) (c : ∀ i, i∉vs → v i=0) :
    let w := correct vs es v
    (∃ bs, documents es w bs ∧ ∀ ts∈bs, ∀ t∈ts, t.length≤8) ∧
    distance vs v w=deficit vs es v ∧
    ∀ z bs, documents es z bs → distance vs v w≤distance vs v z := by
  obtain ⟨p,d⟩ := adjust vs es v (deficit vs es v).toNat a h c (by omega)
  exact ⟨writeFiles _ _ p,d,fun z bs k =>
    Int.le_trans (Int.le_of_eq d) (lower vs es v z a h (Allocation.decode _ _ _ k))⟩

#print axioms optimal
end Transport
end CutModel

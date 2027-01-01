import Std
namespace Flood
variable {α : Type} {E : α → α → Bool} {seen todo : List α} {n : Nat}

def near (E : α → α → Bool) (seen : List α) (y : α) := seen.any (fun x => E x y)

def grow (E : α → α → Bool) : Nat → List α → List α → List α
  | 0, seen, _ => seen
  | n+1, seen, todo =>
    if todo.any (near E seen) then
      grow E n (seen ++ todo.filter (near E seen)) (todo.filter (fun y => !near E seen y))
    else seen

def run (E : α → α → Bool) (x : α) (todo : List α) :=
  grow E todo.length [x] todo

theorem invariant {P : α → Prop} (s : ∀ x ∈ seen, P x)
    (step : ∀ y ∈ todo, ∀ x, P x → E x y = true → P y) :
    ∀ x ∈ grow E n seen todo, P x := by
  induction n generalizing seen todo with
  | zero => exact s
  | succ n ih =>
    rw [grow]
    split
    · apply ih
      · intro x m
        rcases List.mem_append.mp m with a|b
        · exact s x a
        obtain ⟨t,r⟩ := List.mem_filter.mp b
        obtain ⟨y,f,e⟩ := List.any_eq_true.mp r
        exact step x t y (s y f) e
      exact fun _ m => step _ (List.mem_filter.mp m).1
    exact s

theorem complete (h : todo.length ≤ n) :
    seen ⊆ grow E n seen todo ∧
    ∀ y ∈ todo, ∀ x ∈ grow E n seen todo, E x y = true → y ∈ grow E n seen todo := by
  induction n generalizing seen todo with
  | zero =>
    have := List.eq_nil_of_length_eq_zero (Nat.eq_zero_of_le_zero h)
    simp [this,grow]
  | succ n ih =>
    rw [grow]
    split
    · rename_i r
      obtain ⟨z,m,e⟩ := List.any_eq_true.mp r
      have l : (todo.filter (fun y => !near E seen y)).length < todo.length :=
        List.length_filter_lt_length_iff_exists.mpr ⟨z,m,by simp [e]⟩
      obtain ⟨a,b⟩ := ih (seen:=seen ++ todo.filter (near E seen)) (Nat.le_of_lt_succ (Nat.lt_of_lt_of_le l h))
      refine ⟨fun _ m => a (List.mem_append_left _ m),fun y v x p q => ?_⟩
      by_cases u : near E seen y = true
      · exact a (List.mem_append_right _ (List.mem_filter.mpr ⟨v,u⟩))
      exact b y (List.mem_filter.mpr ⟨v,by simp [u]⟩) x p q
    rename_i r
    exact ⟨fun _ m => m,fun y m x v e => False.elim
      (r (List.any_eq_true.mpr ⟨y,m,List.any_eq_true.mpr ⟨x,v,e⟩⟩))⟩

#print axioms complete
#print axioms invariant
end Flood

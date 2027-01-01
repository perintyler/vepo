import GraphOptimum
namespace Envelope
namespace BinaryQuery
open Copies Cells Pricing SignedFace
variable {m a j x y z i k n : Nat} {w s u v : Word}

variable {I : Nat → Prop} {H G : Row} {xs : List Seed}

def One (I : Nat → Prop) (H : Row) :=
  UnitRows I H ∧ ∀ x i, Used I H x i → dist H x i ≤ 1

theorem oneCost (h : One I H) (z : Used I H x i) :
    dist H x i = if x=i then 0 else 1 := by
  by_cases e : x=i
  · subst x
    have r := (shortest (reached z)).2 _ (h.1.refl _ (Cells.visible z))
    simp;omega
  have r : dist H x i ≠ 0 := fun g =>
    e (h.1.zero _ _ (g ▸ (shortest (reached z)).1))
  have := h.2 _ _ z
  simp [e];omega

def ones (w : Word) (i : Nat) := (w.map (fun x => if x=i then 0 else 1)).sum

theorem known (h : One I H) (p : Present I H s i) (x : u ⊆ s) :
    cost H u i = ones u i := by
  unfold cost ones
  exact congrArg List.sum (List.map_congr_left (fun _ l => oneCost h (p _ (x l))))

def value (u v : Word) (i : Nat) := (ones u i : Int) - ones v i

def free (xs : List Seed) (s u v : Word) :=
  let ys := (Pricing.retained xs s).map Seed.label
  ys.filter fun i => ys.all fun j => decide (value u v i ≤ value u v j)

theorem zeroQueries (c : Book I H xs) (h : One I H)
    (b : s ≠ []) (x : u ⊆ s) (y : v ⊆ s) :
    i ∈ free xs s u v ↔ Face I H s u v i (value u v i) := by
  have l (j) : j ∈ (Pricing.retained xs s).map Seed.label ↔ Present I H s j := by
    rw [List.mem_map]
    exact ⟨fun ⟨_,r,e⟩ => e ▸ owner c r,included c b⟩
  have f (j) (p : Present I H s j) : val H u v j = value u v j := by
    rw [val,known h p x,known h p y];rfl
  simp only [free,List.mem_filter,List.all_eq_true,decide_eq_true_eq,l,Face]
  exact ⟨fun ⟨p,r⟩ => ⟨p,f _ p,fun j z => by rw [f j z];exact r _ z⟩,
    fun ⟨p,_,r⟩ => ⟨p,fun j z => by rw [← f j z];exact r _ z⟩⟩

#print axioms zeroQueries
end BinaryQuery
end Envelope

import SignedRecover
namespace Envelope
namespace Pricing
open Copies Cells SignedFace
variable {I : Nat → Prop} {H : Row} {w s u v : Word} {i j n : Nat}

def adjust (w u v : Word) := w ++ u ++ v.flatMap (fun x => w.erase x)

theorem retain (w u v) : w ⊆ adjust w u v :=
  fun _ m => List.mem_append_left _ (List.mem_append_left _ m)

theorem stay (h : u ⊆ w) : adjust w u v ⊆ w := by
  intro x m
  rcases List.mem_append.mp m with a|b
  · exact (List.append_subset.mpr ⟨fun _ y => y,h⟩) a
  obtain ⟨_,_,e⟩ := List.mem_flatMap.mp b
  exact List.erase_subset e

theorem ready (l : 2 ≤ w.length) : 2 ≤ (adjust w u v).length := by
  simp [adjust];omega

theorem size (h : v ⊆ w) :
    (adjust w u v).length + v.length = (v.length+1)*w.length + u.length := by
  induction v with
  | nil => simp [adjust]
  | cons x v ih =>
    have g := ih (fun _ m => h (List.mem_cons_of_mem _ m))
    have t := (List.perm_cons_erase (h (List.mem_cons_self (a:=x)))).length_eq
    simp only [adjust,List.flatMap_cons,List.length_append,List.length_cons,Nat.succ_mul] at *
    omega

theorem amount (h : v ⊆ w) (H : Row) (u : Word) (i : Nat) :
    cost H (adjust w u v) i + cost H v i = (v.length+1)*cost H w i + cost H u i := by
  induction v with
  | nil => simp [adjust,added,show cost H [] i = 0 from rfl]
  | cons x v ih =>
    have g := ih (fun _ m => h (List.mem_cons_of_mem _ m))
    have t := MaxKey.permCost (List.perm_cons_erase (h (List.mem_cons_self (a:=x)))) H i
    have e (z : Word) : cost H (x::z) i = dist H x i + cost H z i := rfl
    simp only [adjust,List.flatMap_cons,added,List.length_cons,Nat.succ_mul,e] at *
    omega

#print axioms amount
#print axioms size
end Pricing
end Envelope

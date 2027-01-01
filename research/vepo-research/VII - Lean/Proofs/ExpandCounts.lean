import CountCases
import ForkValue
namespace Envelope
namespace Winners
open Counts Copies Residual
variable {xs ys u v w : Word} {x i j B : Nat} {I : Nat → Prop} {H : Row}

def expand : Word → Word → Word
  | [], _ => []
  | _::_, [] => []
  | x::xs, y::ys => List.replicate y x ++ expand xs ys

theorem sub : expand xs ys ⊆ xs := by
  induction xs generalizing ys with
  | nil => simp [expand]
  | cons x xs ih =>
    cases ys with
    | nil => simp [expand]
    | cons y ys =>
      intro z m
      rcases List.mem_append.mp m with a|a
      · exact List.mem_cons.mpr (.inl (List.mem_replicate.mp a).2)
      exact List.mem_cons_of_mem _ (ih a)

theorem insertOne (h : x ∈ xs) (ys : Word) :
    ∃ zs, (expand xs zs).Perm (x::expand xs ys) := by
  induction xs generalizing ys with
  | nil => contradiction
  | cons t ts ih =>
    have step (n : Nat) (vs : Word) :
        ∃ zs, (expand (t::ts) zs).Perm (x::expand (t::ts) (n::vs)) := by
      rcases List.mem_cons.mp h with rfl|m
      · exact ⟨(n+1)::vs,by simp [expand,List.replicate_succ]⟩
      obtain ⟨zs,e⟩ := ih m vs
      exact ⟨n::zs,(e.append_left (List.replicate n t)).trans List.perm_middle⟩
    cases ys with
    | cons n vs => exact step n vs
    | nil =>
      have z : expand ts [] = [] := by cases ts <;> rfl
      simpa only [expand,List.replicate_zero,List.nil_append,z] using step 0 []

theorem encode (h : w ⊆ xs) : ∃ ys, (expand xs ys).Perm w := by
  induction w with
  | nil => exact ⟨[],by cases xs <;> simp [expand]⟩
  | cons x w ih =>
    obtain ⟨ys,p⟩ := ih (fun _ m => h (List.mem_cons_of_mem _ m))
    obtain ⟨zs,e⟩ := insertOne (h (by simp : x ∈ x::w)) ys
    exact ⟨zs,e.trans (p.cons x)⟩

theorem dotExpand (f : Nat → Int) :
    dot f xs ys = ((expand xs ys).map f).sum := by
  induction xs generalizing ys with
  | nil => simp [expand,dot]
  | cons x xs ih =>
    cases ys with
    | nil => simp [expand,dot]
    | cons y ys =>
      have e : ((List.replicate y x).map f).sum = f x * y := by
        induction y with
        | zero => simp
        | succ y h => rw [List.replicate_succ,List.map_cons,List.sum_cons,h];grind
      rw [dot,expand,List.map_append,List.sum_append,e,ih]

#print axioms encode
#print axioms dotExpand
end Winners
end Envelope

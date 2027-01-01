import CapTie
import FloodCore
namespace Envelope
namespace SearchWidth
open Edits Atomic Capping Duel.Data Winners Guarded
variable {ids ts : Word} {T U V R : Table} {j k B : Nat} {q : Query}

abbrev Profile := Nat → Option Nat

def profiles (B : Nat) : Word → List Profile
  | [] => [fun _ => none]
  | i::xs => (profiles B xs).flatMap (fun f =>
    (none :: (List.range (B+1)).map some).map fun a x => if x=i then a else f x)

theorem enumerate {p : Profile} (h : ∀ i ∈ ids, ∀ n, p i = some n → n ≤ B) :
    ∃ f ∈ profiles B ids, ∀ i ∈ ids, f i = p i := by
  induction ids with
  | nil => exact ⟨_,List.mem_singleton_self _,by simp⟩
  | cons i xs ih =>
    obtain ⟨f,m,a⟩ := ih (fun x w => h x (List.mem_cons_of_mem _ w))
    have b : p i ∈ none :: (List.range (B+1)).map some := by
      cases e : p i with
      | none => simp
      | some n => simp [Nat.lt_succ_of_le (h i (by simp) n e)]
    refine ⟨_,List.mem_flatMap.mpr ⟨f,m,List.mem_map.mpr ⟨p i,b,rfl⟩⟩,?_⟩
    intro x w
    by_cases z : x=i
    · simp [z]
    simp [z,a x ((List.mem_cons.mp w).resolve_left z)]

def pool (q : Query) (ids ts : Word) (B j : Nat) (T : Table) :=
  ((profiles B ids.eraseDups).map (fun f => Atomic.select T (fun i _ => f i) [j])).filter
    (Guarded.run q ids ts ts T)

theorem accepted (c : Guarded.Correct q) (m : U ∈ pool q ids ts B j T) :
    Edits.Same ids ts T U := (Guarded.runLaw c).mp (List.mem_filter.mp m).2

theorem covers (c : Guarded.Correct q) (m : j ∈ ts) (b : Small ids ts B U)
    (a : Edits.Same ids ts T U) :
    ∃ V ∈ pool q ids ts B j T, Agree ids ts (Atomic.select T U [j]) V := by
  have h : ∀ i ∈ ids.eraseDups, ∀ n, U i j = some n → n ≤ B := by
    intro i w n e
    exact b i j n ⟨List.mem_eraseDups.mp w,by simp [Duel.Data.restrict,m,e]⟩
  obtain ⟨f,p,r⟩ := enumerate (p:=fun i => U i j) h
  let V := Atomic.select T (fun i _ => f i) [j]
  have z : Agree ids ts (Atomic.select T U [j]) V := by
    intro x g
    have y := r x.1 (List.mem_eraseDups.mpr g.1)
    by_cases e : x.2=j <;> simp [Edits.get,Atomic.select,V,e,y]
  exact ⟨V,List.mem_filter.mpr ⟨List.mem_map.mpr ⟨f,p,rfl⟩,
    (Guarded.runLaw c).mpr (Edits.trans (combine a _) (sameAgree z))⟩,z⟩

#print axioms covers
end SearchWidth
end Envelope

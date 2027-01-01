import RankedSearch
namespace Envelope
namespace RankedFork
open AuditWalk Leaves
variable {I : Nat → Prop} {ids w xs : Word} {a b i j x y c n m B d k e T : Nat} {E : Extension}

open Transcript
variable {ys zs : Word}

abbrev Test := Nat → Bool
def eqTo (a : Nat) : Test := fun i => decide (i=a)
def high (t : Nat) : Test := fun i => decide (t≤i)

def menu (ids xs : Word) : List Test :=
  (fun _ => false)::(fun _ => true)::(xs.map eqTo ++ ids.map high)

def part (xs : Word) (t : Test) (v : Bool) := xs.filter (fun i => t i == v)

def can (ids : Word) : Nat → Word → Bool
  | 0,xs => decide (xs.length≤1)
  | k+1,xs => decide (xs.length≤1) || (menu ids xs).any (fun t =>
      can ids k (part xs t false) && can ids k (part xs t true))

variable {t : Test} {v : Bool}

theorem inside : i∈part xs t v ↔ i∈xs ∧ t i=v := by simp [part]

theorem member (g : Listed (visible ids) B xs) (u : t∈menu ids xs) :
    Shape (visible ids) B (fun i => t i=true) := by
  simp only [menu,List.mem_cons,List.mem_append,List.mem_map] at u
  rcases u with rfl|rfl|(⟨c,a,rfl⟩|⟨c,a,rfl⟩)
  · exact .inl (by simp)
  · exact .inr (.inl (by simp))
  · exact .inr (.inr (.inl ⟨c,g _ a,by simp [eqTo]⟩))
  exact .inr (.inr (.inr ⟨c,a,by simp [high]⟩))

theorem represents (g : Listed (visible ids) B xs)
    (a : Shape (visible ids) B (fun i => t i=true)) :
    ∃ r∈menu ids xs, ∀ i∈xs, r i=t i := by
  rcases a with u|u|⟨c,_,u⟩|⟨c,v,u⟩
  · exact ⟨_,List.mem_cons_self,fun i m => (Bool.eq_false_iff.mpr (u i (g i m))).symm⟩
  · exact ⟨fun _ => true,by simp [menu],fun i m => (u i (g i m)).symm⟩
  · by_cases b : c∈xs
    · refine ⟨eqTo c,by simp [menu];grind,?_⟩
      intro i m
      rw [Bool.eq_iff_iff,eqTo,decide_eq_true_eq];exact (u i (g i m)).symm
    refine ⟨fun _ => false,by simp [menu],?_⟩
    intro i m
    exact (Bool.eq_false_iff.mpr (fun z => b ((u i (g i m)).mp z ▸ m))).symm
  refine ⟨high c,?_,?_⟩
  · exact List.mem_cons_of_mem _ (List.mem_cons_of_mem _
      (List.mem_append.mpr (.inr (List.mem_map.mpr ⟨c,v,rfl⟩))))
  intro i m
  rw [Bool.eq_iff_iff,high,decide_eq_true_eq];exact (u i (g i m)).symm

#print axioms member
#print axioms represents
end RankedFork
end Envelope

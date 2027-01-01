import RankedBudget
namespace Envelope
namespace RankedFork
open AuditWalk Leaves
variable {I : Nat → Prop} {ids w xs : Word} {a b i j x y c n m B d k e T : Nat} {E : Extension}

open Transcript
variable {ys zs : Word}

def lamps (n : Nat) := (List.range (n+1)).map (fun i => 2*i+1)
def roots (n : Nat) := (List.range (n+2)).map (fun i => 2*i)
def ceiling (n : Nat) := 2*(n+1)

theorem order : Interleaved (visible (lamps n)) (roots n) := by
  unfold Interleaved roots
  rw [List.pairwise_map]
  apply List.Pairwise.imp_of_mem _ List.pairwise_lt_range
  intro x y _ q u
  rw [List.mem_range] at q
  exact ⟨2*x+1,List.mem_map.mpr ⟨x,List.mem_range.mpr (by omega),rfl⟩,by omega,by omega⟩

theorem domain (v : 0<n) :
    Below (visible (lamps n)) (ceiling n) ∧ Many (visible (lamps n)) ∧
      Listed (visible (lamps n)) (ceiling n) (roots n) := by
  refine ⟨?_,⟨1,3,?_,?_,by decide⟩,?_⟩
  · intro i u
    obtain ⟨j,g,rfl⟩ := List.mem_map.mp u
    rw [List.mem_range] at g
    unfold ceiling
    omega
  · exact List.mem_map.mpr ⟨0,by simp,rfl⟩
  · exact List.mem_map.mpr ⟨1,List.mem_range.mpr (by omega),rfl⟩
  intro i u
  obtain ⟨j,g,rfl⟩ := List.mem_map.mp u
  rw [List.mem_range] at g
  refine ⟨by unfold ceiling;omega,?_⟩
  intro t
  obtain ⟨x,_,y⟩ := List.mem_map.mp t
  omega

theorem contrast (v : 0<n) (T : Nat) :
    let I := visible (lamps n)
    let B := ceiling n
    (Solved I B (roots n) e k T ↔ n+2≤2^(k-e)) ∧
    ((∃ qs : List (Request I B), ForkTests.Spaced T qs ∧ qs.length≤k ∧
      ∀ p : Policies I B, Identifies (roots n) (bit p) qs) ↔ n+1≤k) ∧
    (can (lamps n) (k-e) (roots n)=true ↔ n+2≤2^(k-e)) := by
  obtain ⟨h,m,g⟩ := domain v
  have len : (roots n).length=n+2 := by simp [roots]
  have a := adaptiveExact (e:=e) (k:=k) h m g order T
  rw [len] at a
  refine ⟨a,?_,(decideBudget h m g (distinct order) T).symm.trans a⟩
  rw [fixedExact h m (distinct order) g,len]
  omega

#print axioms contrast
end RankedFork
end Envelope

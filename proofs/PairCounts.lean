import PairDecision
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Stop
open scoped Classical
variable {P : List X → Option Y} {ok a c : Y → Prop} {l : List X}

variable {seeds : List Z} {π : Plan X Y Z} {d r : Int}

namespace Sharp
variable {tag : X → Option Y} {y z : Y}

variable [DecidableEq X]

def counted (xs : List X) := xs.map (fun x => (x,xs.count x))

theorem countValue {p : X × Nat} (h : p∈counted xs) :
    (counted xs).count p=p.2 := by
  obtain ⟨x,_,rfl⟩ := List.mem_map.mp h
  unfold counted
  rw [List.count_eq_countP,List.countP_map]
  change _=xs.count x
  rw [List.count_eq_countP]
  apply List.countP_congr
  intro y _
  simp only [Function.comp_apply,beq_iff_eq,Prod.mk.injEq]
  exact ⟨And.left,fun e => ⟨e,by rw [e];rfl⟩⟩

theorem countedLaw (xs ys : List X) : balanced (counted xs) (counted ys) :=
  fun _ u v => (countValue u).trans (countValue v).symm

theorem atMostOne (xs : List X) (f : X → Nat) (i : Nat) {p : Record X}
    (h : p∈(xs.zipIdx i).map (fun a => (a.1,a.2,f a.1))) :
    ((xs.zipIdx i).map (fun a => (a.1,a.2,f a.1))).count p=1 := by
  induction xs generalizing i with
  | nil => simp at h
  | cons x xs ih =>
    rw [List.zipIdx_cons,List.map_cons] at h ⊢
    rw [List.count_cons]
    by_cases e : (x,i,f x)=p
    · subst p
      have w : (x,i,f x)∉(xs.zipIdx (i+1)).map (fun a => (a.1,a.2,f a.1)) := by
        intro m
        obtain ⟨a,z,t⟩ := List.mem_map.mp m
        have := List.le_snd_of_mem_zipIdx z
        simp only [Prod.mk.injEq] at t
        omega
      simp [List.count_eq_zero_of_not_mem w]
    have u := (List.mem_cons.mp h).resolve_left (Ne.symm e)
    simp [e,ih _ u]

theorem reportLaw (xs ys : List X) : balanced (report xs) (report ys) :=
  fun _ u v => (atMostOne xs (fun x => xs.count x) 0 u).trans
    (atMostOne ys (fun x => ys.count x) 0 v).symm

#print axioms countedLaw
#print axioms reportLaw
end Sharp

end Stop
end Marginal
end Occupancy

import ForkFixed
namespace Envelope
namespace ForkTests
open AuditWalk Leaves
variable {i j x y c n m B d k e : Nat} {w : Word} {E : Extension}

variable {Q : Type} {f : Nat → Q → Bool} {xs ys : Word} {qs : List Q}

def lo (e : Nat) := (e+1)/2
def hi (e : Nat) := e+1-lo e
def toll (n e : Nat) := lo e+n*hi e

theorem balance (h : 0<n) (r : ∀ i∈labels n, ∀ j∈labels n, i≠j →
    e<ys.count i+ys.count j) : toll n e≤ys.length := by
  have l : (labels n).length=n+1 := by simp [labels]
  have t : lo e≤hi e := by unfold hi lo;omega
  have b := capacity (ys:=ys) (distinct (n:=n))
  by_cases a : ∀ i∈labels n, hi e≤ys.count i
  · have d := floorCost a
    rw [l,Nat.succ_mul] at d
    unfold toll
    omega
  obtain ⟨i,g⟩ := Classical.not_forall.mp a
  have m : i∈labels n := by apply Classical.byContradiction;intro v;exact g (fun u => (v u).elim)
  have z : ys.count i<hi e := Nat.lt_of_not_ge (fun u => g (fun _ => u))
  have c : ∀ j∈(labels n).erase i, e+1-ys.count i≤ys.count j := by
    intro j v
    have a : i≠j := by rintro rfl;exact distinct.not_mem_erase v
    have := r i m j (List.erase_subset v) a
    omega
  have p := floorCost c
  rw [List.length_erase_of_mem m,l,Nat.add_sub_cancel] at p
  unfold mass at b
  rw [((List.perm_cons_erase m).map _).sum_nat,List.map_cons,List.sum_cons] at b
  unfold mass at p
  cases n with
  | zero => omega
  | succ n =>
    have := Nat.mul_le_mul_left n (show hi e≤e+1-ys.count i by unfold hi lo at *;omega)
    unfold toll
    rw [Nat.succ_mul] at p ⊢
    unfold hi lo at *
    omega

theorem fixedLower (h : 0<n) (q : Q → Query (n+2))
    (a : ∀ i∈labels n, ∀ u, f i u=reply i (q u))
    (p : Fixed (labels n) f e qs) : toll n e≤qs.length := by
  rw [←List.length_map (f:=fun u => exception (q u))]
  apply balance h
  intro i m j t d
  refine Nat.lt_of_lt_of_le (p i m j t d) (atMost _ ?_)
  intro y u v
  rw [a _ m,a _ t,Bool.eq_iff_iff]
  simp only [reply,decide_eq_true_eq]
  exact singleton _ (present.mp m) (present.mp t) (Ne.symm u) (Ne.symm v)

#print axioms balance
#print axioms fixedLower
end ForkTests
end Envelope

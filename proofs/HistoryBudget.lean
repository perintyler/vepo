import ShortHistory
namespace Envelope
namespace Brief
open Counts Winners Duel
variable {I : Nat → Prop} {H G : Row} {T U : Table} {ids targets u w xs : Word}
  {i j k B : Nat}
variable {asrc bsrc : Word}

def arity : Counter → Nat
  | .reach _ _ => 2
  | .fromLeft e | .fromRight e => 1+e.tail.length

def threshold : Counter → Nat
  | .reach _ _ => 0
  | .fromLeft e | .fromRight e => e.limit

def Budget (k n : Nat) (c : Counter) :=
  1 + arity c ≤ Short.limit k n ∧ threshold c ≤ k * arity c

theorem price (s : Prices T ids k) (m : w ⊆ ids) :
    total T w i ≤ k*w.length := by
  induction w with
  | nil => simp [total]
  | cons x w ih =>
    have a := s x (m (by simp)) i
    have f := ih (fun _ t => m (List.mem_cons_of_mem _ t))
    rw [List.length_cons,Nat.mul_succ]
    change (T x i).getD 0 + total T w i ≤ _
    omega

theorem short (h : Valid H I T) (g : Valid G I U)
    (a : Listed I H ids asrc) (b : Listed I G ids bsrc)
    (s : Prices T ids k) (t : Prices U ids k) (l : 2 ≤ k)
    (e : winner T U ids asrc bsrc = some (i,w)) :
    1+(1+w.tail.length) ≤ Short.limit k ids.length ∧
      total T w i ≤ k*(1+w.tail.length) := by
  obtain ⟨o,_,p⟩ := correct (usable h g) (paired a b) (details e)
  have len : 1+w.tail.length = w.length := by
    have : 2 ≤ w.length := p.1
    rw [List.length_tail];omega
  rw [len]
  exact ⟨bound (mixed s t) l (details e),price s (fun x m => (a.sources x).mpr (o x m))⟩

theorem budget (h : Valid H I T) (g : Valid G I U)
    (a : Listed I H ids asrc) (b : Listed I G ids bsrc)
    (s : Prices T ids k) (t : Prices U ids k) (l : 2 ≤ k) {c : Counter}
    (e : diagnose T U ids asrc bsrc = some c) : Budget k ids.length c := by
  unfold diagnose at e
  split at e
  · rename_i x y z
    cases e
    refine ⟨?_,Nat.zero_le _⟩
    cases ids with
    | nil => simp [mismatch] at z
    | cons v vs =>
      rw [List.length_cons,Short.recur]
      exact Nat.le_trans (by simp [arity];omega : 1+arity (.reach x y) ≤ 2*k)
        (Nat.le_mul_of_pos_right _ (by unfold Short.limit;exact Nat.pow_pos (Nat.mul_pos (by decide) (Nat.mul_pos (by omega) (by omega)))))
  split at e
  · rename_i i w z
    cases e
    exact short h g a b s t l z
  obtain ⟨⟨j,w⟩,z,rfl⟩ := Option.map_eq_some_iff.mp e
  exact short g h b a t s l z

#print axioms budget
end Brief
end Envelope

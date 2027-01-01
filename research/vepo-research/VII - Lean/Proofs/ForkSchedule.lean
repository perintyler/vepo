import ForkArrange
namespace Envelope
namespace ForkTests
open AuditWalk Leaves
variable {i j x y c n m B d k e : Nat} {w : Word} {E : Extension}

variable {Q : Type} {f : Nat → Q → Bool} {xs ys : Word} {qs : List Q}

variable {I : Nat → Prop} {T : Nat}
open Ballot

def Spaced (T : Nat) : List (Ballot.Stable I B) → Prop
  | [] => True
  | q::qs => Later T q ∧ ∃ U, T≤U ∧ (∀ x, q.val.val.extension.fresh x → x<U) ∧ Spaced U qs

theorem anyLabel (m : c∈labels n) (T : Nat) :
    ∃ q : Stable (n+2), Later T q ∧ ∀ i∈labels n,
      ∀ p : Policies (n+2), response p i q=singles i c := by
  rcases present.mp m with z|⟨a,b⟩
  · subst c
    obtain ⟨q,l,h⟩ := askZero (B:=n+2) (T:=n+2+T) (by omega) (by omega)
    refine ⟨q,fun _ f => Nat.le_trans (Nat.le_add_left ..) (l _ f),?_⟩
    intro i t p
    rw [Bool.eq_iff_iff,singles,decide_eq_true_eq]
    exact h _ (present.mp t) p
  obtain ⟨q,l,h⟩ := existsQuestion c a b T
  refine ⟨q,l,?_⟩
  intro i t p
  rw [Bool.eq_iff_iff,singles,decide_eq_true_eq]
  exact h _ t p

theorem lay (a : xs ⊆ labels n) (T : Nat) :
    ∃ qs : List (Stable (n+2)), Spaced T qs ∧ qs.length=xs.length ∧
      ∀ i∈labels n, ∀ j∈labels n, ∀ p : Policies (n+2),
        gap (response p) i j qs=gap singles i j xs := by
  induction xs generalizing T with
  | nil => exact ⟨[],trivial,rfl,by intros;rfl⟩
  | cons c xs ih =>
    obtain ⟨q,l,g⟩ := anyLabel (a List.mem_cons_self) T
    obtain ⟨U,b⟩ := q.val.val.good.legal.1
    obtain ⟨qs,r,d,h⟩ := ih (fun _ m => a (List.mem_cons_of_mem _ m)) (U+T)
    refine ⟨q::qs,⟨l,U+T,by omega,fun _ v => Nat.lt_of_lt_of_le (b _ v) (by omega),r⟩,
      by simp [d],?_⟩
    intro i s j t p
    have z := h i s j t p
    simp only [gap,List.countP_cons,g _ s,g _ t] at *
    rw [z]

theorem fixedExact (h : 0<n) (T : Nat) :
    (∃ qs : List (Stable (n+2)), Spaced T qs ∧ qs.length≤k ∧
      ∀ p : Policies (n+2), Fixed (labels n) (response p) e qs) ↔ toll n e≤k := by
  constructor
  · rintro ⟨qs,_,l,u⟩
    let p : Policies (n+2) := fun _ => Ballot.lead _ _
    exact Nat.le_trans (fixedLower h pack (fun _ m => stableBit p m) (u p)) l
  intro a
  obtain ⟨qs,r,d,z⟩ := lay (covers (n:=n) (e:=e)) T
  refine ⟨qs,r,by rw [d,paid];exact a,?_⟩
  intro p i m j t v
  rw [z _ m _ t,charge v]
  exact twoCost m t v

#print axioms lay
#print axioms fixedExact
end ForkTests
end Envelope

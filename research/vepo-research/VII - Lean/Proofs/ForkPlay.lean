import ForkThreshold
namespace Envelope
namespace ForkTests
open AuditWalk Leaves
variable {i j x y c n m B d k e : Nat} {w : Word} {E : Extension}

open Transcript Conformance
variable {ids : Word} {pop : List Edges} {ts : List Test}

open Classical in
noncomputable def report (u : Panel.World pop) (p : Panel.Rule pop ids)
    (q : Panel.Request pop ids) := decide (Ballot.sees p (expose ids u.val) q.val)

abbrev Strategy (pop : List Edges) (ids : Word) :=
  Tree (Panel.Request pop ids) (Option Bool) (List Bool)

def Rising (T : Nat) : Strategy pop ids → Prop
  | .stop _ => True
  | .ask q next => Ballot.Later T q ∧ ∃ U, T≤U ∧ (∀ x, q.val.val.extension.fresh x → x<U) ∧
      ∀ b, Rising U (next b)

theorem play (a : ts ⊆ Panel.select ids pop) (budget : ts.length+e≤k)
    (T : Nat) (acc : List Bool) :
    ∃ t : Strategy pop ids, Rising T t ∧
      ∀ u : Panel.World pop, ∀ p : Panel.Rule pop ids,
        Retry.Robust (report u p) (acc++Panel.key ts u.val) t e k := by
  induction k generalizing e ts T acc with
  | zero =>
    have : ts=[] := List.eq_nil_of_length_eq_zero (by omega)
    subst ts
    exact ⟨.stop acc,trivial,by intros;simp [Retry.Robust,Panel.key]⟩
  | succ k ih =>
    cases ts with
    | nil => exact ⟨.stop acc,trivial,by intros;simp [Retry.Robust,Panel.key]⟩
    | cons r ts =>
      obtain ⟨q,l,g⟩ := Panel.late (a List.mem_cons_self) T
      obtain ⟨U,b⟩ := q.val.val.good.legal.1
      rw [List.length_cons] at budget
      have sub : ts ⊆ Panel.select ids pop := fun _ m => a (List.mem_cons_of_mem _ m)
      have yes := fun v : Bool => ih (e:=e) sub (by omega) (U+T) (acc++[v])
      obtain ⟨pos,hp,sp⟩ := yes true
      obtain ⟨neg,hn,sn⟩ := yes false
      have miss : ∃ t : Strategy pop ids, Rising (U+T) t ∧
          (0<e → ∀ u : Panel.World pop, ∀ p : Panel.Rule pop ids,
            Retry.Robust (report u p) (acc++Panel.key (r::ts) u.val) t (e-1) k) := by
        by_cases v : 0<e
        · obtain ⟨t,d,z⟩ := ih (e:=e-1) a (by rw [List.length_cons];omega) (U+T) acc
          exact ⟨t,d,fun _ => z⟩
        exact ⟨.stop [],trivial,fun w => (v w).elim⟩
      obtain ⟨noneTree,he,se⟩ := miss
      refine ⟨.ask q (fun
        | none => noneTree
        | some true => pos
        | some false => neg),⟨l,U+T,by omega,fun _ f => Nat.lt_of_lt_of_le (b _ f) (by omega),
          by rintro (_|(_|_)) <;> assumption⟩,?_⟩
      intro u p
      have d : report u p q=Panel.bit u.val r := by
        rw [Bool.eq_iff_iff]
        simp only [report,decide_eq_true_eq,g u p]
      rw [Retry.Robust]
      refine ⟨?_,fun z => se z u p⟩
      rw [d]
      cases w : Panel.bit u.val r
      · simpa [Panel.key,w] using sn u p
      simpa [Panel.key,w] using sp u p

#print axioms play
end ForkTests
end Envelope

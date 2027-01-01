import RankedIssue
namespace Envelope
namespace RankedFork
open AuditWalk Leaves
variable {I : Nat → Prop} {ids w xs : Word} {a b i j x y c n m B d k e T : Nat} {E : Extension}

open Prune Attached Routed
variable {H : Row}

variable {P Q : Nat → Prop}

theorem change (v : Realized I B T P) (e : ∀ i, World I B i → (P i ↔ Q i)) :
    Realized I B T Q := by
  obtain ⟨q,l,g⟩ := v
  exact ⟨q,l,fun i s p => (g i s p).trans (e i s)⟩

theorem realize (h : Below I B) (m : Many I) (T : Nat) (s : Shape I B P) :
    Realized I B T P := by
  rcases s with s|s|⟨c,v,s⟩|⟨a,v,s⟩
  · obtain ⟨a,b,ia,ib,d⟩ := m
    obtain ⟨q,l,g⟩ := issue h ia ib (T:=T+B) (by omega) (h _ ib) 0
    refine ⟨q,fun _ f => Nat.le_trans (Nat.le_add_right ..) (l _ f),?_⟩
    intro i v p
    rw [g]
    refine iff_of_false ?_ (s i v)
    rintro ⟨_,_,r,_⟩
    have bi : i≠b := fun t => v.2 (t.symm ▸ ib)
    have := alternatives h ia ib d (by omega) v r
    omega
  · obtain ⟨a,b,ia,ib,d⟩ := m
    obtain ⟨q,l,g⟩ := issue h ia ib (T:=T+B) (by omega) (h _ ia) 0
    refine ⟨q,fun _ f => Nat.le_trans (Nat.le_add_right ..) (l _ f),?_⟩
    intro i v p
    rw [g,winner h ia ib d (by omega) v]
    exact iff_of_true (.inr (.inl (by omega))) (s i v)
  · exact change (singleton h m v T) (fun i u => (s _ u).symm)
  exact change (cut h m v T) (fun i u => (s _ u).symm)

theorem language (h : Below I B) (m : Many I) (T : Nat) :
    Realized I B T P ↔ Shape I B P := by
  refine ⟨?_,realize h m T⟩
  rintro ⟨q,_,g⟩
  let p : Policies I B := fun _ => Ballot.lead _ _
  rcases classified h p q with t|t|⟨c,v,t⟩|⟨a,v,t⟩
  · exact .inl (fun i w u => t i w ((g i w p).mpr u))
  · exact .inr (.inl (fun i w => (g i w p).mp (t i w)))
  · exact .inr (.inr (.inl ⟨c,v,fun i w => (g i w p).symm.trans (t i w)⟩))
  exact .inr (.inr (.inr ⟨a,v,fun i w => (g i w p).symm.trans (t i w)⟩))

#print axioms language
end RankedFork
end Envelope

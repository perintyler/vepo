import RankedWinner
namespace Envelope
namespace RankedFork
open AuditWalk Leaves
variable {I : Nat → Prop} {ids w xs : Word} {a b i j x y c n m B d k e T : Nat} {E : Extension}

open Prune Attached Routed
variable {H : Row}

def Many (I : Nat → Prop) := ∃ a b, I a ∧ I b ∧ a≠b

theorem other (m : Many I) (a : Nat) : ∃ b, I b ∧ a≠b := by
  obtain ⟨x,y,v,w,d⟩ := m
  by_cases t : a=x
  · exact ⟨y,w,by omega⟩
  exact ⟨x,v,t⟩

theorem issue (h : Below I B) (ia : I a) (ib : I b) (u : B≤T) (o : c<B) (k : Nat) :
    ∃ q : Request I B, Ballot.Later T q ∧ ∀ i, ∀ p : Policies I B,
      bit p i q=true ↔ Picks (Path (bridge a b T k) (row I B i)) (tipsAt T k) c := by
  let r : Routed.Valid I B :=
    ⟨⟨_,_,good (k:=k) h ia ib u,c,o⟩,fun _ g => safe ia ib u g⟩
  have law : ∀ J, Bound I J B → ∀ p : Ballot.Policy I B,
      Ballot.sees p J r ↔ ∃ n, Best (Path (bridge a b T k) J) (tipsAt T k) c n := by
    intro J g p
    rw [Ballot.sees,Ballot.factor r.val.small]
    exact ⟨fun ⟨n,v,_⟩ => ⟨n,v⟩,fun ⟨n,v⟩ => ⟨n,v,fun _ l s =>
      False.elim (Nat.not_lt_of_ge l (low ia ib u g s))⟩⟩
  refine ⟨⟨r,fun J g p t => (law J g p).trans (law J g t).symm⟩,fun _ f => f.1,?_⟩
  intro i p
  exact read h p _

def Realized (I : Nat → Prop) (B T : Nat) (P : Nat → Prop) :=
  ∃ q : Request I B, Ballot.Later T q ∧ ∀ i, World I B i → ∀ p : Policies I B,
    (bit p i q=true ↔ P i)

theorem cut (h : Below I B) (m : Many I) (ia : I a) (T : Nat) :
    Realized I B T (fun i => a≤i) := by
  obtain ⟨b,ib,d⟩ := other m a
  have t := h _ ia
  obtain ⟨q,l,g⟩ := issue h ia ib (T:=T+B) (by omega) t 2
  refine ⟨q,fun _ f => Nat.le_trans (Nat.le_add_right ..) (l _ f),?_⟩
  intro i v p
  rw [g,winner h ia ib d (by omega) v]
  unfold Before
  omega

theorem singleton (h : Below I B) (m : Many I) (v : World I B c) (T : Nat) :
    Realized I B T (fun i => i=c) := by
  obtain ⟨a,b,ia,ib,d⟩ := m
  rcases Nat.eq_or_lt_of_le v.1 with rfl|t
  · obtain ⟨q,l,g⟩ := issue h ia ib (T:=T+c) (by omega) (h _ ia) 3
    refine ⟨q,fun _ f => Nat.le_trans (Nat.le_add_right ..) (l _ f),?_⟩
    intro i z p
    rw [g,winner h ia ib d (by omega) z]
    unfold Before
    omega
  obtain ⟨q,l,g⟩ := issue h ia ib (T:=T+B) (by omega) t 3
  refine ⟨q,fun _ f => Nat.le_trans (Nat.le_add_right ..) (l _ f),?_⟩
  intro i z p
  rw [g,root h ia ib d (by omega) z v.2 t]

#print axioms cut
#print axioms singleton
end RankedFork
end Envelope

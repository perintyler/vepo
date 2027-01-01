import ForkScore
namespace Envelope
namespace ForkTests
open AuditWalk Leaves
variable {i j x y c n m B d k e : Nat} {w : Word} {E : Extension}

open Prune Attached Routed
variable {T : Nat} {H : Row}

theorem onlySix (b : 2≤T) (p : Sum (Path (bridge T) (row i)) (leaves T) 0 n) : n=6 := by
  obtain ⟨_,_,a,⟨_,v,z,r,rfl⟩,rfl⟩ := p
  have : v=0 := r
  have := toZero b a
  have := toZero b z
  omega

theorem testZero (b : 2≤T) (a : Valid T i) :
    (∃ n, Best (Path (bridge T) (row i)) (leaves T) 0 n) ↔ i=0 := by
  constructor
  · rintro ⟨n,h,u⟩
    have := onlySix b h
    rcases a with r|r
    · exact r
    have := u _ _ (five r.1)
    unfold Before at *
    omega
  rintro rfl
  refine ⟨6,six,?_⟩
  intro d m g
  have v := small (i:=0) (B:=T) (.inl rfl) b
  have t := noHigh b (Nat.le_refl _) v g
  have l := baselineOnly b g.choose_spec.choose_spec.1
  have : d=0 := by omega
  subst d
  exact .inr ⟨(onlySix b g).symm,by omega⟩

theorem askZero (b : 2≤B) (u : B≤T) :
    ∃ q : Stable B, Ballot.Later T q ∧ ∀ i, Valid B i →
      ∀ p : Policies B, response p i q=true ↔ i=0 := by
  let r : Routed.Valid (visible ports) B :=
    ⟨⟨_,_,good b u,0,by omega⟩,fun _ h => safe b u h⟩
  have law : ∀ J, Bound (visible ports) J B → ∀ p : Ballot.Policy (visible ports) B,
      Ballot.sees p J r ↔ ∃ n, Best (Path (bridge T) J) (leaves T) 0 n := by
    intro J h p
    rw [Ballot.sees,Ballot.factor r.val.small]
    exact ⟨fun ⟨n,v,_⟩ => ⟨n,v⟩,fun ⟨n,v⟩ => ⟨n,v,fun _ l a =>
      False.elim (Nat.not_lt_of_ge l (noHigh b u h a))⟩⟩
  refine ⟨⟨r,fun J h p t => (law J h p).trans (law J h t).symm⟩,fun _ f => f.1,?_⟩
  intro i a p
  simp only [response,decide_eq_true_eq]
  exact (law _ (small a b) (p i)).trans (testZero (by omega) (by unfold Valid at *;omega))

#print axioms testZero
#print axioms askZero
end ForkTests
end Envelope

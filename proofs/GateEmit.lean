import GatePolicy
namespace Envelope
namespace CoverDAG
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q : Word → Prop} {F f D : Nat → Nat} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover

open Rewire Rewire.Geometry
variable {on : Bool}

abbrev Pairs := List (Nat × Nat)

def costs (w : Word) (x : Nat) : Pairs :=
  w.eraseDups.flatMap fun i =>
    [true,false].map fun b => (rival w i b,fee w i b x)

def exits (w : Word) (a : Nat) (on : Bool) (x : Nat) : Pairs :=
  if on || x != a then (center w,base w)::costs w x else costs w x

theorem costsLaw : (c,n)∈costs w x ↔
    ∃ i∈w, ∃ b, c=rival w i b ∧ n=fee w i b x := by
  simp only [costs,List.mem_flatMap,List.mem_eraseDups,List.mem_map,Prod.mk.injEq]
  constructor
  · rintro ⟨i,p,b,_,rfl,rfl⟩
    exact ⟨i,p,b,rfl,rfl⟩
  rintro ⟨i,p,b,rfl,rfl⟩
  exact ⟨i,p,b,by cases b <;> simp,rfl,rfl⟩

theorem exitsLaw (p : x∈w) : (c,n)∈exits w a on x ↔
    gate w a on x c n ∧ 0<n := by
  have e : (c,n)∈exits w a on x ↔
      ((on=true ∨ x≠a) ∧ c=center w ∧ n=base w) ∨ (c,n)∈costs w x := by
    cases on <;> by_cases h : x=a <;> simp [exits,h]
  rw [e,costsLaw]
  constructor
  · rintro (⟨t,rfl,rfl⟩|⟨i,q,b,rfl,rfl⟩)
    · exact ⟨⟨(centerRow p).mpr ⟨rfl,rfl⟩,t.imp_right Or.inl⟩,by unfold base;omega⟩
    exact ⟨⟨(rivalRow p q).mpr rfl,.inr (.inr (Nat.ne_of_gt (later w i b)))⟩,
      positive w i b x⟩
  rintro ⟨⟨⟨_,s⟩,u⟩,l⟩
  rcases s with ⟨_,rfl⟩|⟨_,rfl,rfl⟩|t
  · omega
  · exact .inl ⟨by simpa using u,rfl,rfl⟩
  exact .inr t

#print axioms costsLaw
#print axioms exitsLaw
end CoverDAG
end Envelope

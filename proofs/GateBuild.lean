import GateBit
namespace Envelope
namespace ForkGate
open RankedFork AuditWalk Leaves ForkClass
variable {ids w u v : Word} {es : Edges} {I : Nat → Prop} {H : Row} {x y z a b c d i j k m n δ T : Nat}

def base (T δ : Nat) := T+3+δ

def arm (δ j : Nat) := if j=0 then 0 else if j=1 then 2+δ else 1

def build (T δ : Nat) (w : Word) : Extension where
  fresh x := T≤x ∧ x<base T δ+w.length
  parents x := if x=T then [] else if x<base T δ then [x-1] else
    let j := x-base T δ
    [(w[j]?).getD 0,T+arm δ j]

def ports (T δ : Nat) (w : Word) := tips (base T δ) w

theorem before (j : Nat) : T+arm δ j < base T δ := by
  unfold base arm
  grind

theorem lower (h : Bound I H T) (a : I x) : x<base T δ :=
  Nat.lt_trans (h.visible _ a) (by unfold base;omega)

theorem late : Late T (build T δ w) := fun _ f => f.1

theorem fresh (r : j<w.length) : (build T δ w).fresh (base T δ+j) := by
  simp only [build,base]
  omega

theorem parents (r : j<w.length) :
    (build T δ w).parents (base T δ+j)=[w[j],T+arm δ j] := by
  have a : T<base T δ := by unfold base;omega
  simp [build,show base T δ+j≠T by omega,show ¬base T δ+j<base T δ by omega,
    List.getElem?_eq_getElem r]

theorem legal (h : Bound I H T) (o : Over I w) : Legal I (build T δ w) := by
  refine ⟨⟨_,fun _ f => f.2⟩,id,?_⟩
  intro x f y p
  by_cases g : x<base T δ
  · have s : x≠T := by rintro rfl;simp [build] at p
    simp [build,s,g] at p
    subst y
    have a := f.1
    exact .inr ⟨⟨by omega,by omega⟩,by simp;omega⟩
  have b := f.2
  obtain ⟨j,r,rfl⟩ : ∃ j, j<w.length ∧ x=base T δ+j := ⟨x-base T δ,by omega,by omega⟩
  rw [parents r] at p
  simp at p
  rcases p with rfl|rfl
  · exact .inl (o _ (List.getElem_mem _))
  have := before (T:=T) (δ:=δ) j
  exact .inr ⟨⟨by omega,by omega⟩,by simp;omega⟩

#print axioms legal
end ForkGate
end Envelope

import WideGap
namespace Envelope
namespace HistoryInterface
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth

def Fits (k : Nat) (I : Nat → Prop) :=
  ∃ ids : Word, ids.length≤k ∧ ∀ x, I x → x∈ids

def Within (k : Nat) (Q P : Policy) :=
  ∀ (I : Nat → Prop) H G B, Fits k I → Bound I H B → Bound I G B →
    UnitRows I H → UnitRows I G → Agree Q I H G → Agree P I H G

def Targets (k : Nat) (P : Policy) (v : Word) :=
  Mixed v ∧ width v≤k ∧ ∃ u, Trial P u ∧ ∃ f, u.map f=v

def CoversAt (k : Nat) (Q P : Policy) :=
  ∀ v, Targets k P v → ∃ w, Q w ∧ Matches w v

theorem overCap (a : Fits k I) (o : Over I w) : width w≤k := by
  obtain ⟨ids,l,p⟩ := a
  exact Nat.le_trans ((Arms.distinct w).length_le_of_subset
    (fun i t => p i (o i (List.mem_eraseDups.mp t)))) l

theorem capLaw : Fits k (members w) ↔ width w≤k :=
  ⟨fun a => overCap a (fun _ t => t),fun l =>
    ⟨w.eraseDups,l,fun _ t => List.mem_eraseDups.mpr t⟩⟩

theorem capTarget : Implies Q (Targets k P) ↔ CoversAt k Q P := by
  rw [Implies,unitLaw,rawLaw]
  exact ⟨fun h v t => h v t t.1,fun h v t _ => h v t⟩

theorem subsetTarget (p : Targets k P v) : ∃ w, P w ∧ Matches w v := by
  obtain ⟨_,_,u,s,f,rfl⟩ := p
  exact HistoryAtom.witness.mp ⟨u,s,f,fun _ => rfl⟩

theorem forward (Q : Policy) (k : Nat) : CoversAt k Q Q := fun _ => subsetTarget

#print axioms overCap
#print axioms capLaw
#print axioms capTarget
#print axioms subsetTarget
end HistoryInterface
end Envelope

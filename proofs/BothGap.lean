import BothLaw
import AttachFork
namespace Envelope
namespace HistoryBoth
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule

open Attached.Fork

def Upgrade (k : Nat) (Q P : Policy) :=
  ∀ (I : Nat → Prop) H G B, Fits k I → Bound I H B → Bound I G B →
    UnitRows I H → UnitRows I G → AgreeOne Q I H G → Agree P I H G

theorem doubled : AgreeOne Q V short (Attached.twice short) := by
  intro w _
  by_cases m : Mixed w
  · apply sound m
    constructor
    · intro i j _ _
      exact ⟨fun ⟨n,p⟩ => ⟨_,n,p,rfl⟩,fun ⟨_,n,p,_⟩ => ⟨n,p⟩⟩
    intro v _ _ f _ i
    constructor
    · rintro ⟨l,n,t⟩
      exact ⟨l,_,Attached.scaleBest.mpr ⟨n,t,rfl⟩⟩
    rintro ⟨l,_,t⟩
    obtain ⟨n,p,_⟩ := Attached.scaleBest.mp t
    exact ⟨l,n,p⟩
  exact (alone hb gb m).mpr (units hu gu)

theorem changed (m : Mixed w) : ¬Seen V short (Attached.twice short) w := by
  intro q
  have p : Mixed [0,1] := mixedLaw.mp (by decide)
  obtain ⟨v,s,b,f,r⟩ := generate (u:=w) (v:=[0,1]) p (by decide)
    (mixedLaw.mpr m) (fun _ => rfl)
  have y := ((HistoryShape.law hb gb m).mp q).2 v s b
  have e : Exact short (Attached.twice short) [0,1] := by
    simpa using transportScores r b p y id (by simp [Over,V])
  have h : Best short [0,1] 2 2 := by
    refine ⟨⟨1,1,by simp [Attached.Fork.short,V],⟨1,0,by simp [Attached.Fork.short,V],rfl,rfl⟩,rfl⟩,?_⟩
    rintro d m ⟨_,_,⟨_,t⟩,⟨_,_,⟨_,u⟩,g,rfl⟩,rfl⟩
    simp only [Sum] at g
    unfold Before;omega
  obtain ⟨n,z,l⟩ := Attached.scaleBest.mp ((e _ _).mp h)
  have := (unique h z).2
  omega

theorem upgrade : Upgrade k Q P ↔ (k<2 ∨ ∀ w, P w → ¬Mixed w) := by
  constructor
  · intro t
    by_cases a : k<2
    · exact .inl a
    have fit : Fits k V := ⟨[0,1],by simp;omega,fun i h => by simp;unfold V at h;omega⟩
    exact .inr fun w p m => changed m (t _ _ _ _ fit hb gb hu gu doubled w p)
  rintro (a|a) I H G B t h g r s _ w p
  · exact noPair (Q:=fun _ => False) (P:=P) a _ _ _ _ t h g r s
      (fun _ z => z.elim) w p
  exact (HistoryShape.alone h g (a w p)).mpr (units r s)

#print axioms doubled
#print axioms changed
#print axioms upgrade
end HistoryBoth
end Envelope

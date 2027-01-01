import FiniteLaw
namespace Envelope
namespace HistoryFinite
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis Transcript

theorem missed (a : ¬Bounded P) (test : X → Word → Prop) (qs : List X) :
    ∃ S, S.length≤qs.length ∧ Part S P ∧ Agreement test qs P (listed S) ∧ ¬Implies (listed S) P := by
  obtain ⟨S,l,p,h⟩ := sample P test qs
  exact ⟨S,l,p,h,fun d => a ⟨_,shortOfList d⟩⟩

def skew (n : Nat) : Word := 1::List.replicate (n+1) 0
def Skew (w : Word) := ∃ n, w=skew n

theorem skewMixed (n : Nat) : Mixed (skew n) :=
  ⟨1,by simp [skew],0,by simp [skew],by decide⟩

theorem oneCount (z : w.count i=1) (r : Ratio v w) (p : 0<v.length) :
    w.length≤v.length := by
  have h := r i
  rw [z,Nat.mul_one] at h
  have := Nat.pos_of_mul_pos_left (show 0<w.length*v.count i from h.symm ▸ p)
  calc
    _ = w.length*1 := by simp
    _ ≤ w.length*v.count i := Nat.mul_le_mul_left _ this
    _ = _ := h

theorem unbounded : ¬Bounded Skew := by
  rintro ⟨B,s⟩
  obtain ⟨v,p,l,r⟩ := s _ ⟨B,rfl⟩ (skewMixed B)
  have h := oneCount (i:=1) (by simp [skew,List.count_replicate]) r p
  simp [skew] at h
  omega

def Scaled (w : Word) := ∃ n, w=FixedProbe.many [0,1] (n+2)

theorem scaled : Short Scaled 2 := by
  rintro w ⟨n,rfl⟩ _
  refine ⟨[0,1],by decide,by decide,?_⟩
  intro i
  rw [FixedProbe.copies,countMany,Nat.mul_comm (n+2) (List.length [0,1])]
  simp only [Nat.mul_assoc]

theorem contrast : Testable Scaled ∧ ¬Testable Skew :=
  ⟨byAnyTree.mpr ⟨2,scaled⟩,fun c => unbounded (byAnyTree.mp c)⟩

#print axioms missed
#print axioms unbounded
#print axioms scaled
#print axioms contrast
end HistoryFinite
end Envelope

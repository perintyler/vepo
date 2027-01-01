import SkewRun
namespace Envelope
namespace ForkReturn
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
variable {A : Row} {q : Question ids T}
open ForkExit ForkSlots ForkWeight ForkSkew

def detects (ids : Word) (es : Edges) (i k : Nat) :=
  Direct (visible ids) (expose ids es) i →
    (∃ n, Across ids es n) → ∃ m, m≤k ∧ Across ids es m

def clear (ids : Word) (es : Edges) (i k : Nat) :=
  Direct (visible ids) (expose ids es) i ∧ Far ids (expose ids es) k

theorem exactCondition (s : Domain ids B i h) :
    (clear ids es i k ↔ InClass ids B i es) ↔ detects ids es i k := by
  rw [member s,ForkClass.common unit s.many s.invisible s.pos]
  constructor
  · rintro e f ⟨n,x,u,y,v,d,p⟩
    apply Classical.byContradiction
    intro b
    have g : Far ids (expose ids es) k := by
      intro a c t w j m r
      exact Nat.lt_of_not_ge fun l => b ⟨m,l,a,t,c,w,j,r.2⟩
    exact (e.mp ⟨f,g⟩).2 x y u v d ⟨n,u,p⟩
  intro t
  constructor
  · rintro ⟨f,g⟩
    refine ⟨f,?_⟩
    rintro x y u v d ⟨n,_,p⟩
    obtain ⟨m,l,a,w,b,r,e,q⟩ := t f ⟨n,x,u,y,v,d,p⟩
    exact Nat.not_le_of_gt (g _ _ w r e m ⟨w,q⟩) l
  rintro ⟨f,p⟩
  exact ⟨f,fun x y u v d n r => (p _ _ u v d ⟨n,r⟩).elim⟩

theorem chainCondition (s : Domain ids B i h) (b : i<T)
    (g : Bound (visible ids) (expose ids es) T) (a : ids⊆w)
    (l : ids.length+n+1≤w.length+2) :
    (ForkSkew.verdict ids w T i n (expose ids es) ↔ InClass ids B i es) ↔
      detects ids es i (ids.length+n+1) := by
  rw [ForkSkew.law g unit s b a,←exactCondition s]
  simp [clear,l]

#print axioms exactCondition
#print axioms chainCondition
end ForkReturn
end Envelope
